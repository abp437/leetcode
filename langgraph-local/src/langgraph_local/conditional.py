from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph

# Apart from the START, END nodes, we'll be creating Router node for applying conditions &route the flow of data
# A router node is used to handle decision making and control graph flow
# We use the add_conditional_edges method for it

TicketCategory = Literal["technical", "billing", "general"]


# 1. Define shared state
class TicketState(TypedDict):
    customer_name: str
    issue: str
    category: TicketCategory
    assigned_department: str
    response: str


# 2. Classification node
def classify_ticket(state: TicketState) -> dict:
    """Classify the customer issue based on keywords."""

    issue = state["issue"].lower()

    if "payment" in issue or "invoice" in issue:
        category = "billing"

    elif "error" in issue or "technical" in issue:
        category = "technical"

    else:
        category = "general"

    return {"category": category}


# 3. Conditional routing function
def route_ticket(state: TicketState) -> TicketCategory:
    """Route the ticket based on its category."""

    return state["category"]


# 4. Technical support node
def technical_support(state: TicketState) -> dict:
    """Assign the ticket to Technical Support."""

    return {
        "assigned_department": "Technical Support",
        "response": "Your issue has been assigned to Technical Support.",
    }


# 5. Billing support node
def billing_support(state: TicketState) -> dict:
    """Assign the ticket to the Billing Department."""

    return {
        "assigned_department": "Billing Department",
        "response": "Your issue has been assigned to Billing.",
    }


# 6. Customer care node
def customer_care(state: TicketState) -> dict:
    """Assign the ticket to Customer Care."""

    return {
        "assigned_department": "Customer Care",
        "response": "Your issue has been assigned to Customer Care.",
    }


# 7. Initialize graph
builder = StateGraph(TicketState)


# 8. Register nodes
builder.add_node("classify_ticket", classify_ticket)
builder.add_node("technical_support", technical_support)
builder.add_node("billing_support", billing_support)
builder.add_node("customer_care", customer_care)


# 9. Define workflow
builder.add_edge(START, "classify_ticket")


# 10. Define conditional routing
builder.add_conditional_edges(
    "classify_ticket",
    route_ticket,
    {
        "technical": "technical_support",
        "billing": "billing_support",
        "general": "customer_care",
    },
)


# 11. Connect nodes to END
builder.add_edge("technical_support", END)
builder.add_edge("billing_support", END)
builder.add_edge("customer_care", END)


# 12. Compile graph
graph = builder.compile()


# 13. Execute workflow
result = graph.invoke(
    {
        "customer_name": "Akshay",
        "issue": "I am facing a payment issue.",
        "category": "general",
        "assigned_department": "",
        "response": "",
    }
)


# 14. Print result
print("\nWorkflow Result:")
print(result)


# 15. Print Mermaid visualization
print("\nGraph Visualization:")
print(graph.get_graph().draw_mermaid())


# Generate a PNG image of the Graph
png_data = graph.get_graph().draw_mermaid_png()

with open("graph.png", "wb") as file:
    file.write(png_data)
