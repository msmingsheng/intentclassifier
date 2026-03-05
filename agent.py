import os
import asyncio
import json
from typing import TypedDict, Annotated, Dict, Any, List, Optional
from src.core.graph import compile_agent_graph
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command
from dotenv import load_dotenv
from src.core.agent.schemas.intent import IntentValue
from src.core.agent.state.agentstate import AgentState
from src.core.agent.schemas.entity import EntityValue

from registry import registry  # Load YAML-based registry

load_dotenv()

async def run_demo():
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    structured_llm = llm.with_structured_output(IntentValue)
    
    config = {"configurable": {"thread_id": "yaml-registry-test"}}
    # Pass both regular LLM and structured LLM
    graph = compile_agent_graph(llm, structured_llm)
    
    user_input = "I want to check my balance for my savings account"
    print(f"\nUser Query: {user_input}")
    
    async for event in graph.astream({"messages": [{"role": "user", "content": user_input}]}, config, stream_mode="updates"):
        if "__interrupt__" in event:
            # Event format: {'__interrupt__': (Interrupt(value={'reason': 'low_confidence', ...}, ...),)}
            interrupt_data = event['__interrupt__'][0].value
            print(f"\n[INTERRUPT] Review needed: {json.dumps(interrupt_data, indent=2)}")
            
            # Simulate human providing a correction or approval
            # In Stage 1, we extracted domain/intent.
            await asyncio.sleep(1) 
            
            # Here we provide the corrected domain/intent if needed
            # We use the same data we got, representing "approval"
            human_input = interrupt_data["extracted"]
            
            print(f"--- Human Approving: {human_input} ---")
            async for update in graph.astream(Command(resume=human_input), config, stream_mode="updates"):
                print(f"Update: {update}")
        else:
            print(f"Update: {event}")

    final_state = await graph.aget_state(config)
    print(f"\nFinal Result: {final_state.values.get('final_response')}")

if __name__ == "__main__":
    if os.environ.get("OPENAI_API_KEY"):
        asyncio.run(run_demo())
    else:
        print("Set OPENAI_API_KEY to run.")
