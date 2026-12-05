# Annotated, provides adds metadata or additional context to the variable without affecting the type itself.
# Sequence, automatically handle the state updates for sequences such as adding new messages to chat history. It handles list manipulations.
from typing import Annotated, Sequence, TypedDict

# BaseMessage is the foundational message for all types of messages
# SystemMessage for providing instructions to an LLM
# Passes data back to an LLM after it calls a tool such as content and the
from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph

# Reducer function, is a rule that controls updates from nodes are combined with the existing state.
# Tells us how to merge the new incoming data in current state.
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

llm = ChatOllama(
    model="qwen2.5:0.5b",
    temperature=0,
    repeat_penalty=1.2,
)


class AgentState(TypedDict):
    """State shared between graph nodes."""

    messages: Annotated[Sequence[BaseMessage], add_messages]


def should_continue(state: AgentState) -> str:
    messages = state["messages"]
    last_message = messages[-1]
    if not last_message.tool_calls:
        return "end"
    return "continue"


@tool
def add(a: int, b: int):
    """This is an addition function that adds 2 numbers together"""
    return a + b


@tool
def subtract(a: int, b: int):
    """This is a subtraction function that subtracts 2 numbers from each other"""
    return a - b


@tool
def multiply(a: int, b: int):
    """This is a multiplication function that multiplies 2 numbers with each other"""
    return a * b


@tool
def divide(a: int, b: int):
    """This is a division function that divides 2 numbers from each other"""
    return a / b


tools = [add, subtract, multiply, divide]

llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = (
    "You are my AI assistant, please answer my query to the best of your ability "
    "and use the available calculator tools when necessary."
)


def model_call(state: AgentState) -> dict:
    response = llm_with_tools.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            *state["messages"],
        ]
    )

    return {"messages": [response]}


builder = StateGraph(AgentState)

tool_node = ToolNode(tools=tools)

builder.add_node("our_agent", model_call)
builder.add_node("tools", tool_node)

builder.add_edge(START, "our_agent")
builder.add_conditional_edges(
    "our_agent",
    should_continue,
    {
        "continue": "tools",
        "end": END,
    },
)
builder.add_edge("tools", "our_agent")

graph = builder.compile()

result = graph.invoke({"messages": [HumanMessage(content="Add 3 and 4")]})
print(result["messages"][-1].content)
