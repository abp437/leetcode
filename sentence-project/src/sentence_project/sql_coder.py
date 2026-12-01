import time
import ollama
import psycopg
import re

def clean_sql(sql):
    # Remove Markdown code fences
    sql = re.sub(r"```sql|```", "", sql, flags=re.IGNORECASE)

    # Find the first SQL statement
    match = re.search(
        r"\b(SELECT|WITH)\b",
        sql,
        flags=re.IGNORECASE
    )

    if not match:
        raise ValueError("No valid SQL query found in model response.")

    sql = sql[match.start():].strip()

    return sql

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
"""


# ------------------------------------------
# USER QUESTION
# ------------------------------------------

question = "Show me all users."


# ------------------------------------------
# PROMPT ENGINEERING
# ------------------------------------------

prompt = f"""
### Task
Generate a PostgreSQL query for the user's question.

### Database Schema
{schema}

### Question
{question}

### Rules
- Return ONLY executable PostgreSQL SQL.
- Start your response with SELECT or WITH.
- Do not include variable assignments.
- Do not include labels or explanations.
- Do not use Markdown code fences.
- Never select the password column.

SQL:
"""


# ------------------------------------------
# SQL GENERATION USING OLLAMA
# ------------------------------------------

start = time.perf_counter()

response = ollama.generate(
    model=LLM_MODEL,
    prompt=prompt,
    options={
        "temperature": 0
    }
)

end = time.perf_counter()

generated_sql = clean_sql(response["response"])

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
