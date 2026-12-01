import time
import ollama
import psycopg


# ------------------------------------------
# MODEL CONFIGURATION
# ------------------------------------------

LLM_MODEL = "sqlcoder:7b"


# ------------------------------------------
# DATABASE CONFIGURATION
# ------------------------------------------

DB_CONFIG = {
    "dbname": "todos_api",
    "user": "postgres",
    "password": "the rock says",
    "host": "localhost",
    "port": 5432
}


# ------------------------------------------
# DATABASE SCHEMA
# ------------------------------------------

schema = """
Table: public.users

Columns:
- id: integer, primary key
- email: text, not null
- password: text
- created_at: timestamp
- provider: text
- provider_id: text
- first_name: text
- last_name: text


Table: public.todo_lists

Columns:
- id: integer, primary key
- user_id: integer, foreign key references users(id), not null
- title: text, not null
- created_at: timestamp


Table: public.todo_items

Columns:
- id: integer, primary key
- list_id: integer, foreign key references todo_lists(id), not null
- content: text, not null
- completed: boolean, not null, default false
- created_at: timestamp


Relationships:

- users.id -> todo_lists.user_id (One-to-Many)
- todo_lists.id -> todo_items.list_id (One-to-Many)
"""


# ------------------------------------------
# USER QUESTION
# ------------------------------------------

question = "Show me all users along with their todo lists and todo items."

# ------------------------------------------
# PROMPT ENGINEERING
# ------------------------------------------

prompt = f"""
### Task
Convert the user's natural-language question into a valid PostgreSQL query.

### Database Schema
{schema}

### User Question
{question}

### Instructions
- Generate one complete, executable PostgreSQL SELECT query.
- Use the exact table and column names provided in the schema.
- Use table aliases where appropriate.
- Use correct JOIN conditions based on foreign-key relationships.
- Use fully qualified column references to avoid ambiguity.
- Never select the password column.
- Return ONLY the SQL query.

### Strict Output Rules
- Start directly with SELECT or WITH.
- Do not include "Question 1", question numbering, or labels.
- Do not repeat the user's question.
- Do not include explanations or comments.
- Do not include Markdown code fences.
- Do not include execution times or additional text.
- Do not generate INSERT, UPDATE, DELETE, DROP, or other modification statements.

### SQL Query:
"""


# ------------------------------------------
# SQL GENERATION USING OLLAMA
# ------------------------------------------

start = time.perf_counter()

response = ollama.generate(
    model=LLM_MODEL,
    prompt=prompt,
    options={
        "temperature": 0,
        "num_predict": 256,
    }
)

raw_sql = response["response"].strip()

# Reconstruct the SQL prefix supplied in the prompt
generated_sql = raw_sql

end = time.perf_counter()

print("\nGenerated SQL Query:")
print(generated_sql)

print(f"\nSQL Generation Time: {end - start:.4f} seconds")


# ------------------------------------------
# TOKEN STATISTICS
# ------------------------------------------

print("\nToken Statistics:")

print("Prompt tokens:", response.get("prompt_eval_count"))
print("Generated tokens:", response.get("eval_count"))

if response.get("eval_duration"):
    inference_time = response["eval_duration"] / 1_000_000_000
    print(f"Generation duration: {inference_time:.4f} seconds")

if response.get("eval_count") and response.get("eval_duration"):
    tokens_per_second = (
        response["eval_count"] /
        (response["eval_duration"] / 1_000_000_000)
    )

    print(f"Generation speed: {tokens_per_second:.2f} tokens/sec")


# ------------------------------------------
# EXECUTE SQL AGAINST POSTGRESQL
# ------------------------------------------

print("\nConnecting to PostgreSQL...")

db_start = time.perf_counter()

try:
    with psycopg.connect(**DB_CONFIG) as conn:

        # Enforce read-only transaction
        conn.execute("SET TRANSACTION READ ONLY")

        with conn.cursor() as cur:

            # Execute generated SQL
            cur.execute(generated_sql)

            results = cur.fetchall()

            columns = [desc.name for desc in cur.description]

            print("\nDatabase Results:")
            print(columns)

            for row in results:
                print(row)

    db_end = time.perf_counter()

    print("\n" + "=" * 40)
    print(f"Database Execution Time: {db_end - db_start:.4f} seconds")
    print("=" * 40)

except Exception as e:
    print("\nDatabase Error:", e)
