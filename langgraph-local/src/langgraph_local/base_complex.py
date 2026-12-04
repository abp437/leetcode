import random
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class AgentState(TypedDict):
    name: str
    guesses: list[int]
    attempts: int
    lower_bound: int
    upper_bound: int
    secret_num: int


# Set up everything to the base
def setup(state: AgentState) -> dict:
    return {
        "secret_num": random.randint(0, 20),
        "name": f"Hey, {state['name']}!",
        "guesses": [],
        "attempts": 0,
        "lower_bound": 0,
        "upper_bound": 20,
    }


# Will do the guess
def guess(state: AgentState) -> dict:
    current_guess = random.randint(state["lower_bound"], state["upper_bound"])

    return {
        "guesses": state["guesses"] + [current_guess],
        "attempts": state["attempts"] + 1,
    }


# Checks whether the last guess was higher than upper bound or lower than lower bound and updates the next bounds for guesses
def hint(state: AgentState) -> dict:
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


# Decides whether the guess was correct and exits or continues guessing
def should_continue_guess(state: AgentState):
    if state["attempts"] == 7 or state["secret_num"] == state["guesses"][-1]:
        return "exit"
    return "continue"


builder = StateGraph(AgentState)

builder.add_node("setup", setup)
builder.add_node("guess", guess)
builder.add_node("hint", hint)

builder.add_edge(START, "setup")
builder.add_edge("setup", "guess")
builder.add_edge("guess", "hint")
builder.add_conditional_edges(
    "hint", should_continue_guess, {"continue": "guess", "exit": END}
)


graph = builder.compile()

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
