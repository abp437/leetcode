from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class AgentState(TypedDict):
    values: list[int]
    name: str
    result: str


def process_values(state: AgentState) -> dict:
    """This function handles multiple different inputs"""

    return {"result": f"Hey {state['name']}! Your sum is {sum(state['values'])}"}


builder = StateGraph(AgentState)

builder.add_node("process_values", process_values)

builder.add_edge(START, "process_values")
builder.add_edge("process_values", END)

# Compile the Graph
graph = builder.compile()

# Invoke the Graph
result = graph.invoke({"result": "", "values": [223, 44, 66], "name": "Akshay Pawar"})

print(result["result"])

# Print Mermaid visualization on console
print("\nGraph Visualization:")
print(graph.get_graph().draw_mermaid())

# Generate a PNG image of the Graph
png_data = graph.get_graph().draw_mermaid_png()

with open("graph.png", "wb") as file:
    file.write(png_data)
