
from typing import TypedDict, Literal

from langchain_ollama import ChatOllama
from langgraph.graph import START, END, StateGraph


# ==========================================
# 1. Initialize Local LLMs
# ==========================================

classifier_llm = ChatOllama(
    model="qwen2.5-coder:3b",
    temperature=0,
)

reasoning_llm = ChatOllama(
    model="deepseek-r1:1.5b",
    temperature=0,
)


# ==========================================
# 2. Define Shared State
# ==========================================

class AgentState(TypedDict):
    question: str
    task_type: str
    answer: str


# ==========================================
# 3. Classification Node
# ==========================================

def classify_question(state: AgentState) -> dict:
    """Classifies the user's question."""

    print("\n[Qwen 2.5 Coder] Classifying question...")

    response = classifier_llm.invoke([
        (
            "system",
            """
            You are a question classification system.

            Classify the user's question into exactly one category:

            CODING:
            - Programming questions
            - Python, Java, C++, etc.
            - Algorithms and data structures
            - Debugging and code explanations

            GENERAL:
            - Everything else
            - Mathematics and logical reasoning
            - General knowledge
            - Conceptual explanations

            Return ONLY one word:
            CODING or GENERAL.

            Do not explain your classification.
            """
        ),
        (
            "human",
            state["question"]
        )
    ])

    result = response.content.strip().upper()

    print(f"[Qwen] Raw classification: {result}")

    task_type = (
        "CODING" if result.startswith("CODING") else "GENERAL"
    )

    print(f"[Qwen] Selected category: {task_type}")

    return {
        "task_type": task_type
    }


# ==========================================
# 4. Coding Agent Node
# ==========================================

def coding_agent(state: AgentState) -> dict:
    """Uses Qwen to answer programming questions."""

    print("\n[Qwen 2.5 Coder] Solving coding question...")

    response = classifier_llm.invoke([
        (
            "system",
            """
            You are an expert Python programming tutor.

            Your job is to solve the user's programming question.

            Follow these instructions:
            1. Answer the question directly.
            2. Never repeat the question as your answer.
            3. Provide working Python code whenever appropriate.
            4. Explain the code step by step.
            5. Include examples where useful.
            6. Do not ask unnecessary follow-up questions.

            Always provide a meaningful answer.
            """
        ),
        (
            "human",
            state["question"]
        )
    ])

    answer = response.content.strip()

    print("\n[Qwen] Generated response:")
    print(answer)

    if not answer:
        answer = "Qwen returned an empty response."

    return {
        "answer": answer
    }


# ==========================================
# 5. General Reasoning Agent Node
# ==========================================

def reasoning_agent(state: AgentState) -> dict:
    """Uses DeepSeek R1 to answer general questions."""

    print("\n[DeepSeek R1] Reasoning through question...")

    response = reasoning_llm.invoke([
        (
            "system",
            """
            You are a helpful AI reasoning assistant.

            Your job is to solve the user's question.

            Follow these instructions:
            1. Understand the actual question.
            2. Think carefully before answering.
            3. Provide a direct and accurate answer.
            4. Explain concepts in simple language.
            5. Include examples wherever appropriate.
            6. Never simply repeat the user's question.

            Always provide a meaningful final answer.
            """
        ),
        (
            "human",
            state["question"]
        )
    ])

    answer = response.content.strip()

    print("\n[DeepSeek] Generated response:")
    print(answer)

    if not answer:
        answer = "DeepSeek returned an empty response."

    return {
        "answer": answer
    }


# ==========================================
# 6. Conditional Routing
# ==========================================

def route_question(
    state: AgentState
) -> Literal["coding", "general"]:

    if state["task_type"] == "CODING":
        return "coding"

    return "general"


# ==========================================
# 7. Build LangGraph Workflow
# ==========================================

builder = StateGraph(AgentState)

# Register nodes
builder.add_node("classify", classify_question)
builder.add_node("coding_agent", coding_agent)
builder.add_node("reasoning_agent", reasoning_agent)

# Define workflow
builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route_question,
    {
        "coding": "coding_agent",
        "general": "reasoning_agent",
    }
)

builder.add_edge("coding_agent", END)
builder.add_edge("reasoning_agent", END)


# ==========================================
# 8. Compile Graph
# ==========================================

graph = builder.compile()


# ==========================================
# 9. Execute Agent
# ==========================================

def run_agent(question: str):

    print("\n" + "=" * 50)
    print("STARTING MULTI-MODEL AGENT")
    print("=" * 50)

    result = graph.invoke({
        "question": question,
        "task_type": "",
        "answer": "",
    })

    print("\n" + "=" * 50)
    print("FINAL RESULT")
    print("=" * 50)

    print("\nQuestion:", result["question"])
    print("Selected Model:", result["task_type"])
    print("\nAnswer:\n")
    print(result["answer"])

    return result


# ==========================================
# 10. Main Execution
# ==========================================

if __name__ == "__main__":

    # Test 1: Coding question
    run_agent(
        "Explain recursion in Python with a working example."
    )

    # Test 2: General reasoning question
    # run_agent(
    #     "A farmer has 17 sheep. All but 9 die. "
    #     "How many sheep are left? Explain."
    # )

    # Test 3: General knowledge question
    # run_agent(
    #     "What is the difference between AI and machine learning?"
    # )

    # Display Mermaid visualization
    print("\n" + "=" * 50)
    print("GRAPH VISUALIZATION")
    print("=" * 50)

    print(graph.get_graph().draw_mermaid())

    # Generate PNG
    png_data = graph.get_graph().draw_mermaid_png()

    with open("multi_model_graph.png", "wb") as file:
        file.write(png_data)

    print("\nGraph saved as multi_model_graph.png")
