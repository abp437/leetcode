# This is the Vector DB which stores the vectors created by Embedding models
import chromadb

# This is the Embedding model which essentially converts information or text into vectors
from sentence_transformers import SentenceTransformer

# Local LLM
import ollama

# Ollama model used for generating answers
LLM_MODEL = "qwen2.5-coder:3b"

# The model to be used for Vector Embeddings, we can use others like Llama, GPT3.5, etc.
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.Client()

# Essentially like creating a collection in MongoDB
collection = client.create_collection("policies")

# These will be fed into the Embedding model to create vectors
policies = [
    "Dogs are allowed in the office on Fridays",
    "Pets can come to work on Furry Fridays",
    "Remote work policy allows 3 days from home",
    "Austin 3:16 says that I just whopped your ass",
    "Jabroni beating, pie eating trail blazing, eyebrow raising",
    "I'm a real American, fights for the rights of every man",
]

# Generate document embeddings, this is where the conversion to vectors happens
# We're converting the text into numerical vectors - Embeddings
embeddings = embedding_model.encode(policies).tolist()

print("Embeddings count:", len(embeddings))

# Store documents and their embeddings
# Add the vectors to the Vector DB
# We need to add both, the documents and embeddings to the DB
collection.add(
    documents=policies,
    embeddings=embeddings,
    ids=[f"policy_{i}" for i in range(len(policies))],
)

# To query the Vector DB we can't query it in plain text
# We need to convert the query into embedding and then pass it on to the Database for query
# Generate query embedding using the SAME model
query = "Texas"
query_embedding = embedding_model.encode(query).tolist()

# Query Vector DB -  ChromaDB
# The amount of results we want to fetch
# Here, we're fetching the 2 most relevant results
results = collection.query(query_embeddings=[query_embedding], n_results=2)

# This is the result which says which document really matches our query
print(results["documents"])

# When dealing with large documents, chunking becomes important.
# Because embedding models have got limitations, when it comes to processing large amounts of text.
# Instead of embedding an entire document as one vector.
# We split it into smaller chunks and generate embeddings for each chunk.
# Langchain provides it's own chunking tools which is essentially for large docs.
# Langchain is a framework which provides us with all the essential tools to create a RAG App.

# The RAG Pipeline essentially contains something like this:
# Source Docs => Chunking => Vector Embeddings => Vector DB


response = ollama.chat(
    model=LLM_MODEL,
    messages=[
        {
            'role': 'user',
            'content': 'Explain SQL JOINs with an example.'
        }
    ]
)

print(response['message']['content'])
