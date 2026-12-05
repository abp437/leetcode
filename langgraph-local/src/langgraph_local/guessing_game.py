import random
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class AgentState(TypedDict):
    """Defines the shared state maintained throughout the guessing workflow."""

    name: str
    guesses: list[int]
    attempts: int
    lower_bound: int
    upper_bound: int
    secret_num: int


def setup(state: AgentState) -> dict:
    """Initializes the secret number, greeting, guesses, and attempt counter."""

    return {
        "secret_num": random.randint(state["lower_bound"], state["upper_bound"]),
        "name": f"Hey, {state['name']}!",
        "guesses": [],
        "attempts": 0,
    }


def guess(state: AgentState) -> dict:
    """Generates a random guess and updates the guesses and attempts."""

    current_guess = random.randint(state["lower_bound"], state["upper_bound"])

    return {
        "guesses": state["guesses"] + [current_guess],
        "attempts": state["attempts"] + 1,
    }


def hint(state: AgentState) -> dict:
    """Updates the guessing boundaries based on the latest guess."""

    last_guess = state["guesses"][-1]

    if last_guess > state["secret_num"]:
        return {
            "upper_bound": last_guess - 1,
        }

    if last_guess < state["secret_num"]:
        return {
            "lower_bound": last_guess + 1,
        }

    return {}


def should_continue_guess(state: AgentState) -> str:
    """Determines whether to continue guessing or terminate the workflow."""

    if state["guesses"][-1] == state["secret_num"]:
        return "exit"

    if state["attempts"] >= 7:
        return "exit"

    return "continue"


# Initialize the state graph
builder = StateGraph(AgentState)

# Register graph nodes
builder.add_node("setup", setup)
builder.add_node("guess", guess)
builder.add_node("hint", hint)

# Define graph execution flow
builder.add_edge(START, "setup")
builder.add_edge("setup", "guess")
builder.add_edge("guess", "hint")
builder.add_conditional_edges(
    "hint", should_continue_guess, {"continue": "guess", "exit": END}
)

# Compile the graph
graph = builder.compile()

# Execute the graph with the initial state
result = graph.invoke(
    {
        "name": "Akshay Pawar",
        "guesses": [],
        "attempts": 0,
        "lower_bound": 1,
        "upper_bound": 20,
        "secret_num": 0,
    }
)

print(result)

# Print Mermaid visualization on console
print("\nGraph Visualization:")
print(graph.get_graph().draw_mermaid())

# Generate a PNG image of the Graph
png_data = graph.get_graph().draw_mermaid_png()

with open("graph.png", "wb") as file:
    file.write(png_data)
