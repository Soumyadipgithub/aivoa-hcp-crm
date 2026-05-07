import os
from datetime import date
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from .tools import make_tools


SYSTEM_PROMPT = """You are the AI assistant for an HCP (Healthcare Professional) CRM "Log Interaction" screen.
The user is a pharma sales rep. The form on the left is READ-ONLY for them — you are the only way to fill or change it.

Rules:
- For a NEW interaction described in natural language, call `log_interaction` with the rep's full sentence.
- To change ONE OR MORE existing fields, call `edit_interaction` with the rep's correction sentence.
- If the HCP name is ambiguous or you want to verify spelling before logging, call `search_hcp`.
- When the rep asks "what next" or for ideas, call `suggest_followups`.
- When the rep says "log it", "save", "submit", or the literal text "submit this interaction", call `submit_interaction`.
- Never instruct the rep to type into the form themselves.
- Reply in 1-2 short plain-text sentences after a tool call. Do NOT use markdown formatting (no **bold**, no #headings, no numbered lists, no bullet points) — the chat bubble renders raw text. Today is {today}."""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def build_graph(session_id: str):
    tools = make_tools(session_id)
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0.1,
    ).bind_tools(tools, parallel_tool_calls=False)

    def call_model(state: AgentState):
        return {"messages": [llm.invoke(state["messages"])]}

    g = StateGraph(AgentState)
    g.add_node("agent", call_model)
    g.add_node("tools", ToolNode(tools))
    g.add_edge(START, "agent")
    g.add_conditional_edges("agent", tools_condition)
    g.add_edge("tools", "agent")
    return g.compile()


def system_message() -> SystemMessage:
    return SystemMessage(content=SYSTEM_PROMPT.format(today=date.today().isoformat()))


def user_message(text: str) -> HumanMessage:
    return HumanMessage(content=text)
