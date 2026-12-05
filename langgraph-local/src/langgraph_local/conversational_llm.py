from typing import TypedDict

from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph

llm = ChatOllama(
    model="qwen2.5:0.5b",
    temperature=0,
)

SYSTEM_PROMPT = """
You are a helpful, intelligent, and knowledgeable AI assistant.

Your goal is to provide accurate, clear, and useful answers.

Guidelines:
- Understand the user's intent before answering.
- Answer the question directly.
- Explain complex topics step by step.
- Use examples whenever helpful.
- Use headings, bullet points, and code blocks when appropriate.
- For programming questions, provide readable and practical code.
- Never invent facts or pretend to know something.
- Acknowledge uncertainty when necessary.
- Avoid unnecessary repetition and filler.
- Adapt explanations to the user's knowledge level.
- Be professional, friendly, and conversational.

Provide detailed answers when necessary, but prioritize
clarity, accuracy, and usefulness over response length.
"""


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

while my_question != "exit":
    agent.invoke({"messages": my_question})
    my_question = input(f"Ask Something to AI {name}:\n")
