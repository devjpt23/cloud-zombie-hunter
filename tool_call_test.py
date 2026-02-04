import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

from main import get_guardrail_candidates, get_inventory, get_policy


def main() -> None:
    load_dotenv()
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is not set.")

    tools = [get_inventory, get_policy, get_guardrail_candidates]
    claude = ChatAnthropic(model="claude-sonnet-4-5-20250929", temperature=0, max_tokens=512)
    claude_with_tools = claude.bind_tools(tools)

    prompt = (
        "Use get_guardrail_candidates with input_path='zombie_resources.json' "
        "and policy_path='policy_rules.json'. Return the candidate IDs only."
    )
    response = claude_with_tools.invoke(prompt)
    print("Tool calls:", response.tool_calls)
    print("Final output:", response.content)


if __name__ == "__main__":
    main()

