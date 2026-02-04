# Zombie Resource Agentic Demo

This project demonstrates an agentic workflow that detects "zombie" cloud
resources from a JSON inventory using policy guardrails and an LLM-driven
ReAct agent.

## What’s Included

- `zombie_resources.json` – sample inventory data
- `policy_rules.json` – company policy rules
- `parse_zombie_resources.py` – guardrail filter tool
- `parse_policies.py` – policy loader tool
- `main.py` – tool definitions (for agent tool binding)
- `tool_call_test.py` – basic tool‑calling test
- `react_agent_bot.py` – LangGraph ReAct agent demo

## Setup

1) Create a virtual environment (uv):
```
cd /home/devjpt23/Desktop/spring26/projects
uv venv
```

2) Install dependencies:
```
uv sync
```

3) Set your Anthropic API key:
```
export ANTHROPIC_API_KEY="your_key_here"
```

## Quick Commands

Print full inventory JSON:
```
uv run python parse_zombie_resources.py --input zombie_resources.json
```

Run guardrails (deterministic filter):
```
uv run python parse_zombie_resources.py \
  --input zombie_resources.json \
  --policy policy_rules.json \
  --guardrails
```

Load policy JSON:
```
uv run python parse_policies.py --policy policy_rules.json
```

Tool-calling test (Anthropic bind_tools):
```
uv run python tool_call_test.py
```

ReAct agent demo:
```
uv run python react_agent_bot.py \
  --query "Use get_guardrail_candidates with input_path='zombie_resources.json' and policy_path='policy_rules.json'."
```

## Demo Flow (Step‑by‑Step)

1) **Inventory input**
   - `zombie_resources.json` (resource fields + activity signals)

2) **Policy rules**
   - `policy_rules.json` (thresholds + exemptions)

3) **Guardrails**
   - `uv run python parse_zombie_resources.py --input zombie_resources.json --policy policy_rules.json --guardrails`
   - Review candidate reasons in output

4) **Tool-calling test**
   - `uv run python tool_call_test.py`
   - Observe tool call output

5) **ReAct agent**
   - `uv run python react_agent_bot.py --query "Use get_guardrail_candidates ..."`
   - Review the final response

6) **Wrap up**
   - Map JSON inputs to real cloud APIs and show how approvals can stop resources

## Notes

- If you see a warning about `create_react_agent`, it’s a deprecation warning
  from LangGraph; the demo still runs.
- Keep the model `claude-3-haiku-20240307` for low cost during the demo.
