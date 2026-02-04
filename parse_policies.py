#!/usr/bin/env python3
import argparse
import json
from typing import Any, Dict


def load_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def run_workflow(policy_path: str) -> Dict[str, Any]:
    return load_json(policy_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse policy rules JSON.")
    parser.add_argument("--policy", default="policy_rules.json", help="Policy rules JSON")
    args = parser.parse_args()

    result = run_workflow(args.policy)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
