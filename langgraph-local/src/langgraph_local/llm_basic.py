from pathlib import Path
from typing import Literal, TypedDict

# LangGraph can integrate with LangChain components
# Thus we are able to access LangChain functions inside LangGraph
from langchain_ollama import ChatOllama
from langgraph.graph import END, START, StateGraph

# ==========================================
# 1. Load Prompts
# ==========================================
PROMPT_DIR = Path(__file__).parent / "prompts"


def load_prompt(filename: str) -> str:
    """Load an individual agent prompt."""

    prompt_file = PROMPT_DIR / filename

    if not prompt_file.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")

    return prompt_file.read_text(encoding="utf-8").strip()


# Load all prompts
CLASSIFIER_PROMPT = load_prompt("classifier.md")
CODING_PROMPT = load_prompt("coding_agent.md")
REASONING_PROMPT = load_prompt("reasoning_agent.md")


# ==========================================
# 2. Initialize Local LLMs
# ==========================================

# Lightweight model for classification
classifier_llm = ChatOllama(
    model="qwen2.5:0.5b",
    temperature=0,
)

# Specialized model for programming questions
coding_llm = ChatOllama(
    model="qwen2.5-coder:3b",
    temperature=0,
)

# Reasoning model for general questions
reasoning_llm = ChatOllama(
    model="deepseek-r1:1.5b",
    temperature=0,
)


# ==========================================
# 3. Define Shared State
# ==========================================
class AgentState(TypedDict):
    question: str
    task_type: Literal["CODING", "GENERAL", ""]
    answer: str


# ==========================================
# 4. Classification Node
# ==========================================
def classify_question(state: AgentState) -> dict:
    """Classifies the user's question using Qwen 0.5B."""

    print("\n[Qwen 2.5 0.5B] Classifying question...")

    # LLMs provide 2 options to process questions.
    # We can `invoke` or `stream` the response the LLM provides.
    # Invoke is one shot response, whereas streaming is chunked response used in Chatbots.
    response = classifier_llm.invoke(
        [
            ("system", CLASSIFIER_PROMPT),
            ("human", state["question"]),
        ]
    )

    result = response.content.strip().upper()

    print(f"\n[DEBUG] Raw classification: {result}")

    # Validate classification output
    if result.startswith("CODING"):
        task_type = "CODING"

    elif result.startswith("GENERAL"):
        task_type = "GENERAL"

    else:
        raise ValueError(f"Unexpected classification response: {result}")

    print(f"[Qwen] Selected category: {task_type}")

    return {"task_type": task_type}


# ==========================================
# 5. Coding Agent Node
# ==========================================
def coding_agent(state: AgentState) -> dict:
    """Uses Qwen Coder 3B to answer programming questions."""

    print("\n[Qwen 2.5 Coder 3B] Solving coding question...\n")

    answer_parts = []

    for chunk in coding_llm.stream(
        [
            ("system", CODING_PROMPT),
            ("human", state["question"]),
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

    return {"answer": answer}


# ==========================================
# 6. General Reasoning Agent Node
# ==========================================
def reasoning_agent(state: AgentState) -> dict:
    """Uses DeepSeek R1 1.5B to answer general questions."""

    print("\n[DeepSeek R1 1.5B] Reasoning through question...\n")

    answer_parts = []

    for chunk in reasoning_llm.stream(
        [
            ("system", REASONING_PROMPT),
            ("human", state["question"]),
        ]
    ):
        content = chunk.content

        if isinstance(content, str):
            print(content, end="", flush=True)
            answer_parts.append(content)

    answer = "".join(answer_parts).strip()

    if not answer:
        answer = "DeepSeek returned an empty response."

    print("\n")

    return {"answer": answer}


# ==========================================
# 7. Conditional Routing
# ==========================================
def route_question(
    state: AgentState,
) -> Literal["coding", "general"]:

    print("\n[Router] Checking classification...")

    if state["task_type"] == "CODING":
        print("[Router] Sending to Coding Agent")

        return "coding"

    print("[Router] Sending to General Reasoning Agent")

    return "general"


# ==========================================
# 8. Build LangGraph Workflow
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
    },
)

builder.add_edge("coding_agent", END)
builder.add_edge("reasoning_agent", END)


# ==========================================
# 9. Compile Graph
# ==========================================
graph = builder.compile()


# ==========================================
# 10. Execute Agent
# ==========================================
def run_agent(question: str):
    print("\n" + "=" * 50)
    print("STARTING MULTI-MODEL AGENT")
    print("=" * 50)

    result = graph.invoke(
        {
            "question": question,
            "task_type": "",
            "answer": "",
        }
    )

    print("\n" + "=" * 50)
    print("FINAL RESULT")
    print("=" * 50)

    print("\nQuestion:", result["question"])
    print("Selected Category:", result["task_type"])
    print("\nAnswer:\n")
    print(result["answer"])

    return result


# ==========================================
# 11. Main Execution
# ==========================================
if __name__ == "__main__":
    # Test 1: Coding question
    run_agent("Explain recursion in Python with a working example.")

    # Test 2: General reasoning question
    # run_agent("A farmer has 17 sheep. All but 9 die. How many sheep are left? Explain.")

    # Test 3: General knowledge question
    # run_agent("What is the difference between AI and machine learning?")

    # Test 4: Mathematics
    # run_agent("What is 125 multiplied by 24?")

    # Test 5: Programming
    # run_agent("Write a Python function to check whether a number is prime.")

    # ======================================
    # Graph Visualization
    # ======================================

    print("\n" + "=" * 50)
    print("GRAPH VISUALIZATION")
    print("=" * 50)

    print(graph.get_graph().draw_mermaid())

    # Generate PNG
    png_data = graph.get_graph().draw_mermaid_png()

    output_file = Path(__file__).parent / "multi_model_graph.png"

    with open(output_file, "wb") as file:
        file.write(png_data)

    print(f"\nGraph saved as {output_file}")
