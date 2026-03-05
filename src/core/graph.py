import os
import asyncio
from typing import TypedDict, Annotated, Dict, Any, List, Optional
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from src.core.agent.schemas.intent import IntentValue
from src.core.agent.state.agentstate import AgentState
from .node import classifier_node, executor_node

def compile_agent_graph(llm, structured_llm) -> StateGraph[AgentState]:
    """Compiles the agent graph with both structured and unstructured LLM support."""
    builder = StateGraph(AgentState)
    
    # Use factories to create node functions
    builder.add_node("classifier", classifier_node(structured_llm))
    builder.add_node("executor", executor_node(llm))

    builder.add_edge(START, "classifier")
    builder.add_edge("classifier", "executor")
    builder.add_edge("executor", END)

    memory = InMemorySaver()
    return builder.compile(checkpointer=memory)
