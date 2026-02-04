#!/usr/bin/env python3
import argparse
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

ISO_FORMATS = ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ")


def parse_iso8601(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    for fmt in ISO_FORMATS:
        try:
            return datetime.strptime(value, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def days_between(older: Optional[datetime], newer: datetime) -> Optional[int]:
    if older is None:
        return None
    delta = newer - older
    return max(0, int(delta.total_seconds() // 86400))


def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def run_workflow(input_path: str) -> Dict[str, Any]:
    return load_json(input_path)


def get_last_touch(resource: Dict[str, Any]) -> Optional[datetime]:
    timestamps = [
        parse_iso8601(resource.get("last_activity_at")),
        parse_iso8601(resource.get("last_read_at")),
        parse_iso8601(resource.get("last_write_at")),
    ]
    timestamps = [value for value in timestamps if value]
    return max(timestamps) if timestamps else None


def is_exempt(resource: Dict[str, Any], policy: Dict[str, Any]) -> Tuple[bool, List[str]]:
    reasons: List[str] = []
    if resource.get("policy_exempt", False):
        reasons.append("policy_exempt=true")
    lifecycle = resource.get("lifecycle")
    if lifecycle in set(policy.get("exempt_lifecycle", [])):
        reasons.append(f"lifecycle={lifecycle}")
    tags = set(resource.get("tags", []))
    exempt_tags = set(policy.get("exempt_tags", []))
    matched = sorted(list(tags.intersection(exempt_tags)))
    if matched:
        reasons.append(f"exempt_tags={','.join(matched)}")
    owner = resource.get("owner")
    if owner and owner in set(policy.get("exempt_owners", [])):
        reasons.append(f"exempt_owner={owner}")
    return (len(reasons) > 0), reasons


def guardrail_filter(input_path: str, policy_path: str) -> Dict[str, Any]:
    inventory = load_json(input_path)
    policy = load_json(policy_path)
    now = datetime.now(timezone.utc)
    resources = inventory.get("resources", [])

    defaults = policy.get("defaults", {})
    min_age_days = int(defaults.get("min_age_days", 0))
    idle_days_default = int(defaults.get("idle_days", 30))
    idle_days_by_type = policy.get("idle_days_by_type", {})
    active_states = set(policy.get("active_states", ["running", "available"]))
    require_all_activity = bool(policy.get("require_all_activity", False))

    candidates: List[Dict[str, Any]] = []
    excluded: List[Dict[str, Any]] = []

    for resource in resources:
        reasons: List[str] = []
        missing: List[str] = []
        for field in ("id", "type", "state"):
            if not resource.get(field):
                missing.append(field)
        if missing:
            excluded.append(
                {
                    "resource": resource,
                    "reason": f"missing_required_fields={','.join(missing)}",
                }
            )
            continue

        if resource.get("state") not in active_states:
            excluded.append({"resource": resource, "reason": "inactive_state"})
            continue

        exempt, exempt_reasons = is_exempt(resource, policy)
        if exempt:
            excluded.append({"resource": resource, "reason": "; ".join(exempt_reasons)})
            continue

        created_at = parse_iso8601(resource.get("created_at"))
        age_days = days_between(created_at, now)
        if age_days is not None and age_days < min_age_days:
            excluded.append({"resource": resource, "reason": "below_min_age"})
            continue

        last_touch = get_last_touch(resource)
        idle_days = days_between(last_touch, now)
        if idle_days is None:
            if require_all_activity:
                excluded.append({"resource": resource, "reason": "missing_activity_timestamps"})
                continue
            reasons.append("missing_activity_timestamps")

        idle_days_threshold = int(idle_days_by_type.get(resource.get("type"), idle_days_default))
        if idle_days is None:
            idle_days = idle_days_threshold + 1

        if idle_days < idle_days_threshold:
            excluded.append({"resource": resource, "reason": "below_idle_threshold"})
            continue

        reasons.append(f"idle_days={idle_days} >= {idle_days_threshold}")
        if age_days is not None:
            reasons.append(f"age_days={age_days}")

        candidates.append(
            {
                "resource": resource,
                "metrics": {
                    "age_days": age_days,
                    "idle_days": idle_days,
                    "idle_days_threshold": idle_days_threshold,
                    "last_touch_at": last_touch.strftime("%Y-%m-%dT%H:%M:%SZ") if last_touch else None,
                },
                "guardrail_reasons": reasons,
            }
        )

    return {
        "status": "ok",
        "message": "Guardrail filter complete.",
        "candidates": candidates,
        "excluded": excluded,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse zombie resource inventory JSON.")
    parser.add_argument("--input", default="zombie_resources.json", help="Input inventory JSON")
    parser.add_argument("--policy", help="Policy rules JSON")
    parser.add_argument(
        "--guardrails",
        action="store_true",
        help="Apply guardrails using the policy rules",
    )
    args = parser.parse_args()

    if args.guardrails:
        if not args.policy:
            raise SystemExit("--policy is required when --guardrails is set.")
        result = guardrail_filter(args.input, args.policy)
    else:
        result = run_workflow(args.input)

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

