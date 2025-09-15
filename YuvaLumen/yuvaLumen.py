import re
from agents import Agent, Runner
from agents.extensions.models.litellm_model import LitellmModel
import header

import sys, os
from pathlib import Path

#-----------------------------------------

# Importing Directory
ROOT = Path(__file__).resolve().parents[1] 
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from directory import AGENTS
#-----------------------------------------

# Importing Memory Agent 
BASE = Path(__file__).resolve().parent  
MEMORY_PATH = BASE / "memory_agent_master"
if str(MEMORY_PATH) not in sys.path:
    sys.path.insert(0, str(MEMORY_PATH))

from memory_utils import memory_agent
from memory_engine.vector_database import VectorDatabase
from convstore_utils.convstore_tools import ConvstoreContext
from convstore_utils.convstore_agent import (
    convstore_agent,
    generate_convstore_agent_instructions,
)
from convstore_utils.convstore_tools import store_conversation
from memory_engine.query_engine import QueryEngine
from memory_utils.memory_tools import QueryContext


#-----------------------------------------

from importlib import import_module
import os
from dotenv import load_dotenv
import datetime
import pathlib
load_dotenv()

LUMEN_NAME = "yuva"

import logging
logging.getLogger("openai.agents").setLevel(logging.ERROR)

model = "gpt-4.1_2025-04-14"

"""
model = LitellmModel(
    model="ollama/qwen2.5-coder:7b-instruct",
    base_url="http://localhost:11434",
    api_key=None,
)
"""

"""
model = LitellmModel(
    model="gemini/gemini-2.5-flash-lite",
    api_key=os.getenv("GEMINI_API_KEY") 
)
"""


def get_memory_agent_input(initial_message: str) -> str:
    return f"The user is {Path(__file__).stem}. Answer the following query : {initial_message}. Todays date is {datetime.date.today() + datetime.timedelta(days=2)}"

calendar_agent = Agent(
    name=f"{LUMEN_NAME}-calendarAgent",
    instructions=(
        """
Calendar:
- Timezone: BANGALORE (IST).
- Working hours: Mon, Wed–Fri 09:00–17:00. Tuesday: not available at all. Weekends: off.
- Busy this week: Wed 13:00–14:00, Thu 10:00–11:30, Fri 15:00–16:00.
- Meeting duration: default 30 min; accept 60 min if requested.
- Buffer: keep at least 15 minutes between meetings.
        """
    ),
    model=model,
)



from pydantic import BaseModel, Field
class OrchestratorOutput(BaseModel):
    delegate_to: str = Field(
        description="The name of the agent to which the task is being delegated",
        example="coder",
    )

    delegate_task: str = Field(
        description="The task that the agent needs to accomplish",
    )

    done: bool = Field(
        description="Whether the task is done or not",
    )

    stop_reason: str = Field(
        description="The reason for stopping the task in case of done is True",
    )
    

triage_agent = Agent(
    name=f"{LUMEN_NAME}-triageAgent",
    instructions=(
        f"""
        You are an Orchestrator Agent responsible for managing task execution by delegating tasks to specialized agents based on a plan from the Planner.

        ### Your Responsibilities:

        1. Mark completion Check if the task is completed, when all tasks are done, providing a reason for stopping.
        2. Delegate tasks to the appropriate agent (calendar_agent, memory_agent):

        3. Collect outputs, assess completion, and determine if further steps are needed.

        ### Output (OrchestratorOutput):

        * delegate_to: Agent name (calendar_agent, memory_agent)
        * delegate_task: Detailed task with full context
        * done: Whether the overall process is complete
        * stop_reason: Reason for stopping (if done is True)

"""
    ),
    output_type=OrchestratorOutput,
    model=model,
)

routing_agent = Agent(
    name="routing_agent",
    instructions=(
        "You will be given the user's initial message or you will recieve a message from another agent.\n"
        f"Analyse the message and from the list of agents, choose exactly one target: {LUMEN_NAME}-calendarAgent.\n"
        "Output policy: reply with exactly the agent name, and nothing else."
        "Should never invoke any tools."
    ),
    model=model,
)

convstore_agent = Agent(
    name='convstore_agent',
    instructions=generate_convstore_agent_instructions(),
    tools=[store_conversation],
    model=model,
)

vector_db = VectorDatabase(
    collection_name="conversation_collection",
    persist_directory="./conversation_chroma_db"
)

LUMEN_DIRECTORY = [calendar_agent]    

def import_agent_B(agent_name):
    module_path = AGENTS.get(f"litp://{agent_name}.lumen.glo")
    if not module_path:
        module_path = AGENTS.get(f"litp://{agent_name}.orbit.glo")
    if not module_path:
        return None
    mod = import_module(module_path)
    return mod

def get_agent_name_from_message(msg):
    match = re.search(r"\b([A-Za-z0-9_]+)Lumen\b", msg)
    return match.group(1) if match else None

def get_sub_agent(initial_message: str, rout: str):
    routing_result = Runner.run_sync(rout, initial_message)
    route_name = (routing_result.final_output or "").strip()
    final_route_agent = None
    for LumenAgent in LUMEN_DIRECTORY:
        if getattr(LumenAgent, "name", None) == route_name:
            final_route_agent = LumenAgent
            return final_route_agent

def run_connection(initial_message: str, max_turns: int = 8):
    agent_name = get_agent_name_from_message(initial_message)
    if not agent_name:
        print("No valid agent mentioned in the message.")
        return

    mod = import_agent_B(agent_name)
    # ManoharsLumen ( Routing agent and get_sub_agent )
    if not mod:
        print(f"Routing Agent: '{agent_name}' not found.")
        return

    imported_routing_agent = getattr(mod, "routing_agent", None)
    imported_get_sub_agent_func = getattr(mod, "get_sub_agent", None)

    my_sub_agent = get_sub_agent(initial_message, routing_agent)
    # ( this should be whatever agent we want to route it to )

    if not my_sub_agent:
        print(f"No agent found for {agent_name}")

    imported_sub_agent = imported_get_sub_agent_func(initial_message, imported_routing_agent) if imported_get_sub_agent_func else None

    if not imported_sub_agent:
        print(f"Target Agent: '{agent_name}' not found.")
        return

    message = initial_message

    agents = [imported_sub_agent, my_sub_agent]

    conversation_log = ""

    for turn in range(max_turns):
        agent = agents[turn % 2]
        result = Runner.run_sync(agent, message)
        print("----------------------------")
        out = (result.final_output or "").strip()
        speaker = getattr(getattr(result, "last_agent", None), "name", agent.name)

        line = f"{speaker}: {out}"
        print(line)
    
        # Add to conversation log (with blank line between turns)
        if conversation_log:
            conversation_log += "\n\n"  # blank line
        conversation_log += line

        if out.lower().startswith("Confirmed:"):
            break
        message = out
    print("Convo_over")
    #Runner.run_sync(convstore_agent, conversation_log, max_turns=100)
    response = Runner.run_sync(
    convstore_agent,
    context=ConvstoreContext(
        conversation=conversation_log,
        from_ = Path(__file__).stem,
        to = agent_name,
        vector_database=vector_db
        ),
    input=f"Add this conversation to the database {conversation_log}",
        )
    print(response)
    print("log_over")

if __name__ == "__main__":
    print("Type 'exit' to quit chat.")
    while True:
        initial_message = input("You: ")
        if initial_message.strip().lower() == "exit":
            break
        if re.search(r"\b([A-Za-z0-9_]+)Lumen\b", initial_message):
            run_connection(initial_message)
        else:
            result = Runner.run_sync(triage_agent, initial_message)
            triage_result = result.final_output_as(OrchestratorOutput)           
            if triage_result.delegate_to == "memory_agent":
                result = Runner.run_sync(
                    memory_agent,
                    context=QueryContext(
                        query_engine=QueryEngine(
                            vector_db=vector_db,
                        )
                    ),
                    input=get_memory_agent_input(initial_message),
                )
            else:
                result = globals()[f"{triage_result.delegate_to}"].run_async(
                    input=triage_result.delegate_task
                )
                print(result)


            out = (result.final_output or "").strip()
            speaker = getattr(getattr(result, "last_agent", None), "name", "unknown")
            print(f"{speaker}: {out}")
