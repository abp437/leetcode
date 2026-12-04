from typing import Dict, TypedDict

# Think of it like a framework which helps you design and manage the flow of tasks, using a Graoh structure
# Here, START & END are nodes
from langgraph.graph import END, START, StateGraph


# Now we're building the AgentState which is basically the shared state across the Graph
class AgentState(TypedDict):
    name: str
    greeting: str
    farewell: str


def greeting_node(state: AgentState) -> dict:
    """Simple node that adds a greeting message to the state"""

    # Return just the updated part of the state, not the entire state. LangGraph manages it & is preferred.
    return {"greeting": f"Hey, {state['name']}!"}


def farewell_node(state: AgentState) -> dict:
    """Simple node that adds a farewell message to the state"""

    # Return just the updated part of the state, not the entire state. LangGraph manages it & is preferred.
    return {"farewell": f"Bye, {state['name']}!"}


builder = StateGraph(AgentState)

# Add nodes
builder.add_node("greeting_node", greeting_node)
builder.add_node("farewell_node", farewell_node)

# Add edges between nodes
builder.add_edge(START, "greeting_node")
builder.add_edge("greeting_node", "farewell_node")
builder.add_edge("farewell_node", END)

# Compile the Graph
graph = builder.compile()

# Invoke the Graph
result = graph.invoke({"greeting": "", "farewell": "", "name": "Akshay Pawar"})

print(result)

# Print the Graph in the console
print(graph.get_graph().draw_mermaid())

# Generate a PNG image of the Graph
png_data = graph.get_graph().draw_mermaid_png()

with open("graph.png", "wb") as file:
    file.write(png_data)
