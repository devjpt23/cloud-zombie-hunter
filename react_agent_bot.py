import argparse
import os
from nava import play
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.prebuilt import create_react_agent

from main import get_guardrail_candidates, get_inventory, get_policy


SYS_PROMPT = """Act as a helpful assistant.
Use the tools at your disposal to perform tasks as needed.
  - get_inventory: load the full resource inventory JSON.
  - get_policy: load the company policy JSON.
  - get_guardrail_candidates: use policy guardrails to list zombie candidates.
"""


prompt_template = ChatPromptTemplate.from_messages(
    [
        ("system", SYS_PROMPT),
        MessagesPlaceholder(variable_name="messages"),
    ]
)


def format_final_message(message) -> str:
    content = getattr(message, "content", "")
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join([part.strip() for part in parts if part.strip()])
    return str(content).strip()


def main() -> None:

    print("Fetching data from cloud...")
    play("fetchingData.wav")
    
    
    load_dotenv()
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is not set.")

    parser = argparse.ArgumentParser(description="Run a LangGraph ReAct agent.")
    parser.add_argument(
        "--query",
        default=(
            "List zombie candidates using get_guardrail_candidates with "
            "input_path='zombie_resources.json' and policy_path='policy_rules.json'."
        ),
        help="User query for the agent.",
    )
    args = parser.parse_args()

    tools = [get_inventory, get_policy, get_guardrail_candidates]
    model = ChatAnthropic(model="claude-3-haiku-20240307", temperature=0, max_tokens=512)
    agent = create_react_agent(model, tools=tools, prompt=prompt_template)

    response = agent.invoke({"messages": [("user", args.query)]})
    final_message = response["messages"][-1]
    print(format_final_message(final_message))


if __name__ == "__main__":
    main()

