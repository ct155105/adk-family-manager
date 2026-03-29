# ADK Family Manager

Family activity planning agent built with Google's Agent Development Kit (ADK).

**ADK documentation**: https://google.github.io/adk-docs/ (source: https://github.com/google/adk-python)

Always consult the ADK docs when working with unfamiliar ADK features or patterns.

## How to run

```bash
source .venv/bin/activate
adk run family_manager      # CLI chat
adk web family_manager      # browser UI
```

Requires Vertex AI credentials. See `.env` for project config (`ct-agent-builder-demo`, `us-central1`).

## Project structure

```
family_manager/agent.py    — Root orchestrator (LlmAgent) + generator/critic pipeline
weather_agent/agent.py     — Weather forecasts via Open-Meteo API (output_key="weather_context")
weather_agent/tools/       — open_meteo.py: get_weather_forecast()
events_agent/agent.py      — Kid-friendly events via google_search (output_key="events_context")
dining_agent/agent.py      — Restaurant recommendations via google_search (built-in)
shared/config.py           — LOCATIONS dict for Columbus/Cincinnati (coords, URLs, etc.)
shared/tools.py            — Shared function tools (get_current_date)
shared/family.py           — Children's birthdates/interests, dynamic age calculation
shared/callbacks.py        — before_agent_callback: set_family_context (populates state)
my_agent/, ct_test_agent/  — Old prototypes, not used
```

## Architecture: Generator/Critic Pipeline

```
root_agent (LlmAgent) — conversational orchestrator
  └── AgentTool(planning_pipeline)
        planning_pipeline (LoopAgent, max_iterations=3)
          └── pipeline_steps (SequentialAgent, before_agent_callback=set_family_context)
                ├── gather (ParallelAgent)
                │     ├── weather_agent  → state["weather_context"]
                │     └── events_agent   → state["events_context"]
                ├── suggestion_agent     → state["suggestions"]
                ├── critic_panel (ParallelAgent)
                │     ├── age_critic          → state["age_score"]
                │     ├── weather_critic      → state["weather_score"]
                │     ├── interest_critic     → state["interest_score"]
                │     └── practicality_critic → state["practicality_score"]
                └── arbiter_agent        → state["critic_feedback"] or exit_loop
```

## ADK patterns and gotchas

### Session state and instruction templates

ADK replaces `{key}` placeholders in agent instructions from session state at runtime:
- `{key}` — required, raises KeyError if missing
- `{key?}` — optional, replaced with empty string if missing
- State is written via `output_key` (agent response → state) or `callback_context.state[key] = val` in callbacks

### before_agent_callback

Runs before any agent (LlmAgent or workflow agents like SequentialAgent). Defined on `BaseAgent`.
```python
def my_callback(callback_context):
    callback_context.state["key"] = "value"
    return None  # proceed normally (return Content to skip agent)
```

### Agent-as-tool (AgentTool) vs sub_agents

ADK has two ways to compose agents:

- **`sub_agents=[...]`** — LLM-driven delegation via `transfer_to_agent()`. ADK injects transfer function tools into each sub-agent. **Do not use this when a sub-agent has `google_search`** — the injected transfer tools (function declarations) conflict with the built-in search tool on Vertex AI, causing: `400 INVALID_ARGUMENT: Multiple tools are supported only when they are all search tools.`

- **`tools=[AgentTool(agent=...)]`** — Wraps an agent as a callable function tool. The wrapped agent runs independently with no transfer tools injected. **Use this pattern** for agents that have `google_search` or other built-in search tools.

### SingleFlow for google_search in workflow agents

Setting `disallow_transfer_to_parent=True` + `disallow_transfer_to_peers=True` on an LlmAgent with no sub_agents forces `SingleFlow` — no transfer function tools are injected. This allows `google_search` agents to safely be sub_agents of workflow agents (SequentialAgent, ParallelAgent, LoopAgent).

### Tool types

- **Function tools**: Plain Python functions. The function name, type hints, and docstring become the tool schema the LLM sees. Example: `get_weather_forecast()` in `weather_agent/tools/open_meteo.py`.
- **Built-in tools**: `google_search` from `google.adk.tools`. **CRITICAL: Cannot be mixed with function tools on the same agent on Vertex AI.** An agent must have ONLY `google_search` or ONLY function tools — never both.
- **AgentTool**: Wraps an entire agent as a function tool. Import: `from google.adk.tools.agent_tool import AgentTool`.
- **exit_loop**: `from google.adk.tools.exit_loop_tool import exit_loop`. Sets `escalate=True` to break out of a LoopAgent.

### Workflow agents

```python
from google.adk.agents.sequential_agent import SequentialAgent  # runs sub_agents in order
from google.adk.agents.parallel_agent import ParallelAgent      # runs sub_agents concurrently
from google.adk.agents.loop_agent import LoopAgent              # loops until exit_loop or max_iterations
```

### Agent definition convention

Each agent is a Python package with:
- `__init__.py` containing `from . import agent`
- `agent.py` defining `root_agent = Agent(...)`
- Optional `tools/` subdirectory for custom function tools

### Key imports

```python
from google.adk.agents.llm_agent import Agent          # LlmAgent
from google.adk.tools import google_search              # built-in search
from google.adk.tools.agent_tool import AgentTool       # wrap agent as tool
from google.adk.tools.exit_loop_tool import exit_loop   # break out of LoopAgent
```

## Future phases

- **Google Places API**: Structured restaurant data (replace google_search on dining_agent)
- **Deployment**: Cloud Run or Vertex AI Agent Engine
