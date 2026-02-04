
from langchain_core.tools import tool

from parse_policies import run_workflow as load_policy
from parse_zombie_resources import guardrail_filter, run_workflow as load_inventory


@tool
def get_inventory(input_path: str) -> dict:
    """Load the full resource inventory JSON from disk."""
    return load_inventory(input_path)


@tool
def get_policy(policy_path: str) -> dict:
    """Load the company policy JSON from disk."""
    return load_policy(policy_path)


@tool
def get_guardrail_candidates(input_path: str, policy_path: str) -> dict:
    """Apply guardrails and return candidates plus excluded resources."""
    return guardrail_filter(input_path, policy_path)
