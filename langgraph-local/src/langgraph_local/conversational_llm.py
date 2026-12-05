from pathlib import Path
from typing import TypedDict

from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph

llm = ChatOllama(
    model="qwen2.5:0.5b",
    temperature=0,
    repeat_penalty=1.2,
)

SYSTEM_PROMPT = (Path(__file__).parent / "prompt.md").read_text().strip()


class AgentState(TypedDict):
    """Define the state structure used to store conversation messages."""

    messages: list[HumanMessage]


# Invoke LLM
# def process(state: AgentState):
#     """Invoke the LLM and print its complete response."""
#     response = llm.invoke(
#         [
#             (
#                 "system",
#                 SYSTEM_PROMPT,
#             ),
#             ("human", state["messages"]),
#         ]
#     )
#
#     result = response.content.strip()
#     print(result)


# Stream LLM
def process(state: AgentState):
    """Stream the LLM response, print chunks, and collect the complete answer."""
    print("AI: ")
    answer_parts = [""]

    for chunk in llm.stream(
        [
            ("system", SYSTEM_PROMPT),
            ("human", state["messages"]),
        ]
    ):
        content = chunk.content

        if isinstance(content, str):
            print(content, end="", flush=True)
            answer_parts.append(content)

    answer = "".join(answer_parts).strip()

    if not answer:
        answer = "Qwen Coder returned an empty response."

    print("\n")


builder = StateGraph(AgentState)
builder.add_node("process", process)
builder.add_edge(START, "process")
builder.add_edge("process", END)

agent = builder.compile()

name = input("Enter your name: ")
my_question = input(f"Ask Something to AI {name}:\n")

while my_question != "exit" and my_question != "quit":
    agent.invoke({"messages": my_question})
    my_question = input(f"Ask Something to AI {name}:\n")
