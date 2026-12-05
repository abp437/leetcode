import random
from pathlib import Path
from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

llm = ChatOllama(
    model="dolphin-mistral:latest",
    temperature=0,
    repeat_penalty=1.2,
)

SYSTEM_PROMPT = (Path(__file__).parent / "prompt.md").read_text().strip()


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def process(state: AgentState):
    response = llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            *state["messages"],
        ]
    )

    print(f"AI: {response.content}")

    return {"messages": [response]}


builder = StateGraph(AgentState)

builder.add_node("process", process)

builder.add_edge(START, "process")
builder.add_edge("process", END)

graph = builder.compile()

conversation_history = []
adjectives = ["Pineapple", "Sunlight", "Sweetie", "Jumbo", "Poppy", "Gudgulya"]
name = random.choice(adjectives)

while True:
    question = input(f"\n{name}: ").strip()

    if question.lower() in ("exit", "quit"):
        print("Goodbye!")
        break

    if not question:
        continue

    conversation_history.append(HumanMessage(content=question))
    result = graph.invoke({"messages": conversation_history})
    conversation_history = result["messages"]
