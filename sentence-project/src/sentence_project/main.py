import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.Client()

collection = client.create_collection("policies")

policies = [
    "Dogs are allowed in the office on Fridays",
    "Pets can come to work on Furry Fridays",
    "Remote work policy allows 3 days from home",
    "Austin 3:16 says that I just whopped your ass",
    "Jabroni beating, pie eating trail blazing, eyebrow raising",
    "I'm a real American, fights for the rights of every man"
]

# Generate document embeddings
embeddings = model.encode(policies).tolist()

print("Embeddings count:", len(embeddings))

# Store documents and their embeddings
collection.add(
    documents=policies,
    embeddings=embeddings,
    ids=[f"policy_{i}" for i in range(len(policies))]
)

# Generate query embedding using the SAME model
query = "Texas"
query_embedding = model.encode(query).tolist()

# Query ChromaDB
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=2
)

print(results["documents"])
