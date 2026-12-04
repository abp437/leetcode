import random
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class AgentState(TypedDict):
    name: str
    numbers: list[int]
    counter: int


def greeting_node(state: AgentState) -> dict:
    return {"name": f"Hi there, {state['name']}!", "counter": 0}


def random_node(state: AgentState) -> dict:
    state["numbers"].append(random.randint(0, 10))
    return {"numbers": state["numbers"], "counter": state["counter"] + 1}


def loop_until_five(state: AgentState) -> str:
    if state["counter"] == 5:
        return "exit"
    return "loop"


builder = StateGraph(AgentState)
builder.add_node("greeting_node", greeting_node)
builder.add_node("random_node", random_node)

builder.add_edge(START, "greeting_node")
builder.add_edge("greeting_node", "random_node")
builder.add_conditional_edges(
    "random_node", loop_until_five, {"loop": "random_node", "exit": END}
)

graph = builder.compile()

result = graph.invoke(
    {
        "name": "Akshay Pawar",
        "numbers": [],
        "counter": -20,
    }
)


print(result)

# # Print Mermaid visualization on console
# print("\nGraph Visualization:")
# print(graph.get_graph().draw_mermaid())
#
# # Generate a PNG image of the Graph
# png_data = graph.get_graph().draw_mermaid_png()
#
# with open("graph.png", "wb") as file:
#     file.write(png_data)
