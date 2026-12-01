
import time

# This is the Vector DB which stores the vectors created by Embedding models
import chromadb

# Embedding model
from sentence_transformers import SentenceTransformer

# Local LLM
import ollama


# ------------------------------------------
# TOTAL EXECUTION TIMER
# ------------------------------------------

total_start = time.perf_counter()


# Ollama model used for generating answers
LLM_MODEL = "qwen2.5-coder:3b"


# ------------------------------------------
# 1. LOAD EMBEDDING MODEL
# ------------------------------------------

start = time.perf_counter()

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

end = time.perf_counter()

print(f"Embedding model loading time: {end - start:.4f} seconds")


# ------------------------------------------
# 2. INITIALIZE CHROMADB
# ------------------------------------------

start = time.perf_counter()

client = chromadb.Client()

collection = client.create_collection("policies")

end = time.perf_counter()

print(f"ChromaDB initialization time: {end - start:.4f} seconds")


# ------------------------------------------
# 3. DOCUMENTS
# ------------------------------------------

policies = [
    "Dogs are allowed in the office on Fridays",
    "Pets can come to work on Furry Fridays",
    "Remote work policy allows 3 days from home",
    "Austin 3:16 says that I just whopped your ass",
    "Jabroni beating, pie eating trail blazing, eyebrow raising",
    "I'm a real American, fights for the rights of every man",
]


# ------------------------------------------
# 4. GENERATE DOCUMENT EMBEDDINGS
# ------------------------------------------

start = time.perf_counter()

embeddings = embedding_model.encode(policies).tolist()

end = time.perf_counter()

print("Embeddings count:", len(embeddings))
print(f"Document embedding time: {end - start:.4f} seconds")


# ------------------------------------------
# 5. STORE DOCUMENTS AND EMBEDDINGS
# ------------------------------------------

start = time.perf_counter()

collection.add(
    documents=policies,
    embeddings=embeddings,
    ids=[f"policy_{i}" for i in range(len(policies))],
)

end = time.perf_counter()

print(f"Document storage time: {end - start:.4f} seconds")


# ------------------------------------------
# 6. GENERATE QUERY EMBEDDING
# ------------------------------------------

query = "Texas"

start = time.perf_counter()

query_embedding = embedding_model.encode(query).tolist()

end = time.perf_counter()

print(f"Query embedding time: {end - start:.4f} seconds")


# ------------------------------------------
# 7. QUERY CHROMADB
# ------------------------------------------

start = time.perf_counter()

results = collection.query(
    query_embeddings=[query_embedding],
    n_results=2
)

end = time.perf_counter()

print("\nRetrieved Documents:")
print(results["documents"])

print(f"ChromaDB retrieval time: {end - start:.4f} seconds")


# ------------------------------------------
# 8. SEND PROMPT TO OLLAMA
# ------------------------------------------

start = time.perf_counter()

response = ollama.chat(
    model=LLM_MODEL,
    messages=[
        {
            'role': 'user',
            'content': 'Explain SQL JOINs with an example.'
        }
    ]
)

end = time.perf_counter()

print("\nLLM Response:")
print(response['message']['content'])

print(f"Ollama inference time: {end - start:.4f} seconds")


# ------------------------------------------
# 9. TOTAL EXECUTION TIME
# ------------------------------------------

total_end = time.perf_counter()

print("\n" + "=" * 40)
print(f"TOTAL EXECUTION TIME: {total_end - total_start:.4f} seconds")
print("=" * 40)
