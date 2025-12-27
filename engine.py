import os
import json
import operator
from datetime import datetime
from typing import Annotated, TypedDict, List
from dotenv import load_dotenv

from langchain_mistralai import ChatMistralAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

load_dotenv()

# DEFINITION
class DebateState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    round_count: int
    topic: str
    memory_snapshots: Annotated[List[dict], operator.add] 
    next_agent: str


# LLMS 
llm_agent_1 = ChatMistralAI(model="mistral-large-2512") # Agent 1
llm_agent_2 = ChatMistralAI(model="ministral-14b-2512") # Agent 2
llm_judge = ChatMistralAI(model="ministral-14b-2512") # Judgment

# Agent (A)

def agent_a_node(state: DebateState):
    """Scientific Realist"""
    round_num = state.get('round_count', 0) + 1

    # Memory Slice

    relevant_history = state['messages'][-2:] if state['messages'] else []
    context = "\n".join([f"{m.name}: {m.content}" for m in relevant_history])
    
    prompt = f"You are a Scientific Realist. Topic: {state['topic']}. Respond to: {context}"
    response = llm_agent_1.invoke([SystemMessage(content=prompt)])
    
    return {
        "messages": [HumanMessage(content=response.content, name="Scientist")],
        "round_count": round_num,
        "next_agent": "AgentB",
        "memory_snapshots": [{
            "round": round_num, "agent": "Scientist", 
            "content": response.content, "timestamp": datetime.now().isoformat()
        }]
    }

def agent_b_node(state: DebateState):
    """Existential Philosopher"""
    round_num = state.get('round_count', 0) + 1
    relevant_history = state['messages'][-2:]
    context = "\n".join([f"{m.name}: {m.content}" for m in relevant_history])
    
    prompt = f"You are an Existential Philosopher. Topic: {state['topic']}. Counter: {context}"
    response = llm_agent_2.invoke([SystemMessage(content=prompt)])
    
    return {
        "messages": [HumanMessage(content=response.content, name="Philosopher")],
        "round_count": round_num,
        "next_agent": "AgentA",
        "memory_snapshots": [{
            "round": round_num, "agent": "Philosopher", 
            "content": response.content, "timestamp": datetime.now().isoformat()
        }]
    }

def judge_node(state: DebateState):
    """Judgment & Final Logging Node"""
    transcript = "\n".join([f"{m.name}: {m.content}" for m in state['messages']])
    verdict = llm_judge.invoke(f"Review this 8-round debate:\n{transcript}\nDeclare winner & justify.")
    
    # Persistent JSON Log 
    log_data = {
        "metadata": {"topic": state['topic'], "rounds": state['round_count']},
        "turns": state['memory_snapshots'],
        "final_verdict": verdict.content
    }
    filename = f"debate_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(log_data, f, indent=4)
        
    return {"messages": [HumanMessage(content=verdict.content, name="Judge")]}


# ROUNDS CONTROLLER (COORDINATOR) 
def coordinator(state: DebateState):
    if state["round_count"] >= 8: return "Judge" # Exactly 8 rounds 
    return state["next_agent"]


# BUILD DAG 
builder = StateGraph(DebateState)
builder.add_node("AgentA", agent_a_node)
builder.add_node("AgentB", agent_b_node)
builder.add_node("Judge", judge_node)
builder.set_entry_point("AgentA")
builder.add_conditional_edges("AgentA", coordinator, {"AgentB": "AgentB", "Judge": "Judge"})
builder.add_conditional_edges("AgentB", coordinator, {"AgentA": "AgentA", "Judge": "Judge"})
builder.add_edge("Judge", END)
debate_app = builder.compile()