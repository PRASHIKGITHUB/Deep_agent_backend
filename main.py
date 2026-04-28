from deepagents import create_deep_agent
from tools import get_tool_by_name
import json
from pathlib import Path
from copilotkit import CopilotKitMiddleware, LangGraphAGUIAgent
from ag_ui_langgraph import add_langgraph_fastapi_endpoint
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.memory import MemorySaver


# Load agents
with open("agents.json", "r") as f:
    agent_dictionary = json.load(f)

subagents = []
for entry in agent_dictionary:
    if not isinstance(entry, dict):
        raise ValueError("Each agent registry entry must be an object")

    name = str(entry.get("name", "")).strip()
    prompt_file_path = str(entry.get("skills", "")).strip()
    available_tools = [get_tool_by_name(v) for v in entry.get("tools", [])]

    if not name:
        raise ValueError("Agent registry entry missing name")
    if not prompt_file_path:
        raise ValueError(f"Missing prompt_file for {name}")

    system_prompt = Path(prompt_file_path).read_text(encoding="utf-8")
    subagents.append({
        "name": name,
        "description": f"Specialist: {name}",
        "system_prompt": system_prompt,
        "tools": available_tools,
    })

# Create agent
agent = create_deep_agent(
    system_prompt="You are an expert friendly research assistant.",
    model="gpt-4o-mini",
    subagents=subagents,
    middleware=[CopilotKitMiddleware()],
    checkpointer=MemorySaver(),
)

# FastAPI app
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Patch missing method (known SDK bug)
if not hasattr(LangGraphAGUIAgent, "dict_repr"):
    LangGraphAGUIAgent.dict_repr = lambda self: {
        "name": self.name,
        "description": getattr(self, "description", ""),
    }

add_langgraph_fastapi_endpoint(
    app=app,
    agent=LangGraphAGUIAgent(
        name="my_agent",
        description="Research assistant",
        graph=agent,
    ),
    path="/copilotkit",
)

@app.get("/health")
def health():
    return {"status": "ok"}