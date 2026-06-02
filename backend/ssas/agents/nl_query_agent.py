# import os
# import json
# import sqlite3
# from dotenv import load_dotenv
# import google.generativeai as genai
# from ssas.database.db import get_connection, DB_PATH
# from ssas.agents.progress_tracker import (
#     get_cohort_summary, compute_trainer_impact_score, generate_narrative
# )

# load_dotenv()
# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
# model = genai.GenerativeModel("gemini-2.5-flash")

# # ── Step 1: Get full DB schema as context ──────────────────────
# def get_schema() -> str:
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
#     tables = cursor.fetchall()
#     schema = ""
#     for (table,) in tables:
#         cursor.execute(f"PRAGMA table_info({table})")
#         cols = cursor.fetchall()
#         col_names = ", ".join([c[1] for c in cols])
#         schema += f"Table '{table}': columns = [{col_names}]\n"
#     conn.close()
#     return schema

# # ── Step 2: LLM converts question → SQL ───────────────────────
# SQL_PROMPT = """
# You are a SQLite expert. Given the schema below, write a single valid 
# SQLite SELECT query to answer the user's question.

# Rules:
# - Return ONLY the SQL query, nothing else
# - No markdown, no explanation, no semicolons at the end
# - Use JOINs when needed (students, sessions, scores tables)
# - All score columns are REAL values between 1.0 and 5.0
# - 'overall' is the weighted composite score
# - Use student name from the students table

# Schema:
# {schema}

# User question: {question}
# """

# def question_to_sql(question: str) -> str:
#     schema = get_schema()
#     prompt = SQL_PROMPT.format(schema=schema, question=question)
#     response = model.generate_content(prompt)
#     sql = response.text.strip()
#     # Strip markdown if present
#     if sql.startswith("```"):
#         sql = sql.split("```")[1]
#         if sql.startswith("sql"):
#             sql = sql[3:]
#     return sql.strip()

# # ── Step 3: Run SQL safely ─────────────────────────────────────
# def run_sql(sql: str) -> tuple:
#     """Returns (columns, rows) or raises an error."""
#     conn = sqlite3.connect(DB_PATH)
#     cursor = conn.cursor()
#     cursor.execute(sql)
#     columns = [desc[0] for desc in cursor.description]
#     rows = cursor.fetchall()
#     conn.close()
#     return columns, rows

# # ── Step 4: LLM converts results → plain English ──────────────
# ANSWER_PROMPT = """
# You are a helpful assistant for a soft skills trainer.
# The trainer asked: "{question}"

# The database returned these results:
# Columns: {columns}
# Rows: {rows}

# Write a clear, concise, plain English answer (2-4 sentences max).
# Focus on what the trainer actually needs to know.
# If the result is empty, say so clearly.
# """

# def results_to_answer(question: str, columns: list, rows: list) -> str:
#     prompt = ANSWER_PROMPT.format(
#         question=question,
#         columns=columns,
#         rows=rows[:20]  # cap at 20 rows for token efficiency
#     )
#     response = model.generate_content(prompt)
#     return response.text.strip()

# # ── Main: Full NL Query Pipeline ───────────────────────────────
# def ask(question: str) -> dict:
#     """
#     Input:  plain English question
#     Output: dict with sql, columns, rows, answer
#     """
#     print(f"\nQuestion: {question}")

#     try:
#         sql = question_to_sql(question)
#         print(f"SQL: {sql}")

#         columns, rows = run_sql(sql)
#         print(f"Rows returned: {len(rows)}")

#         answer = results_to_answer(question, columns, rows)
#         print(f"Answer: {answer}")

#         return {
#             "question": question,
#             "sql":      sql,
#             "columns":  columns,
#             "rows":     rows,
#             "answer":   answer,
#             "error":    None
#         }

#     except Exception as e:
#         error_msg = f"Could not process query: {str(e)}"
#         print(f"Error: {error_msg}")
#         return {
#             "question": question,
#             "sql":      None,
#             "columns":  [],
#             "rows":     [],
#             "answer":   error_msg,
#             "error":    str(e)
#         }

# # ── Test ───────────────────────────────────────────────────────
# if __name__ == "__main__":
#     questions = [
#         "Who improved the most overall?",
#         "Which students have a communication score below 3?",
#         "Who has the highest leadership score?",
#         "Which session type produced the best results?",
#         "How many sessions has each student attended?",
#     ]
#     for q in questions:
#         result = ask(q)
#         print(f"\n{'='*50}")
#         print(f"Q: {result['question']}")
#         print(f"A: {result['answer']}")

import os
import json
from dotenv import load_dotenv
from groq import Groq
from ssas.database.db import get_supabase_client

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL  = "llama-3.3-70b-versatile"  # fast, free tier, great for SQL

# ── Step 1: Get schema from Supabase ──────────────────────────
# Since we can't introspect Supabase like SQLite PRAGMA,
# we hardcode the schema — it never changes anyway.
def get_schema() -> str:
    return """
Table 'students': columns = [id (text), name (text), email (text), baseline (jsonb), created_at (timestamp)]

Table 'sessions': columns = [session_id (text), date (date), type (text), notes (text)]

Table 'scores': columns = [
    score_id (int),
    student_id (text),
    session_id (text),
    communication (float), teamwork (float), adaptability (float),
    leadership (float), emotional_intelligence (float),
    critical_thinking (float), creative_thinking (float),
    overall (float),
    scored_at (timestamp)
]

SPECIAL FUNCTION — use this for ALL improvement/progress questions:

  SELECT * FROM get_student_progress()

This function returns:
  student_id, name, baseline_score, latest_score, improvement

Examples:
  - "Who improved the most?"
    → SELECT name, improvement FROM get_student_progress() ORDER BY improvement DESC LIMIT 1

  - "Which students improved?"
    → SELECT name, baseline_score, latest_score, improvement FROM get_student_progress() WHERE improvement > 0 ORDER BY improvement DESC

  - "Who got worse?"
    → SELECT name, baseline_score, latest_score, improvement FROM get_student_progress() WHERE improvement < 0

  - "Show all students progress"
    → SELECT name, baseline_score, latest_score, improvement FROM get_student_progress() ORDER BY improvement DESC

  - "Students with no change"
    → SELECT name, baseline_score, latest_score FROM get_student_progress() WHERE improvement = 0
    
CRITICAL MATCHING RULES FOR NAMES:
- User inputs for student names can be lowercase, uppercase, or have spaces (e.g., 'ahmed khan' or 'Ahmed khan').
- ALWAYS make name filtering case-insensitive and robust by using the PostgreSQL 'ILIKE' operator or wrapping the column in TRIM(LOWER(name)).
- Example for specific student lookup: 
    SELECT * FROM scores WHERE student_id = (SELECT id FROM students WHERE name ILIKE '%ahmed khan%') ORDER BY scored_at DESC LIMIT 1;

For questions NOT about improvement (e.g. latest scores, session counts, dimension scores):
  - Use the students, sessions, scores tables directly
  - Use DISTINCT ON (student_id) ORDER BY student_id, scored_at DESC for latest score per student
  - Never use LATERAL joins
  - Never use LAG() in WHERE clauses
  - Never join on score_id
  - All score columns are floats between 1.0 and 5.0
  - Use PostgreSQL syntax only
"""

# ── Step 2: Question → SQL (Groq) ─────────────────────────────
SQL_PROMPT = """You are a PostgreSQL expert working with a Supabase database.
Given the schema below, write a single valid PostgreSQL SELECT query to answer the user's question.

STRICT RULES:
- Return ONLY the raw SQL query — no markdown, no explanation, no semicolons at the end
- Use PostgreSQL syntax — NOT SQLite
- Never use LATERAL joins — use subqueries or CTEs instead
- Never use LAG() or window functions in WHERE clauses — use CTEs or subqueries
- Never use score_id to join — always join on student_id and session_id
- For "who improved" questions: compare first session score to last session score using MIN/MAX on scored_at
- For improvement: latest overall > earliest overall means improvement
- All score columns are floats between 1.0 and 5.0
- Never use DROP, DELETE, UPDATE, INSERT or any mutating statement
- If the question is unanswerable from this schema, return: SELECT 'unanswerable' AS result

PREFERRED PATTERNS:

-- Finding first and last score per student:
WITH first_scores AS (
  SELECT student_id, overall,
         ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY scored_at ASC) as rn
  FROM scores
),
last_scores AS (
  SELECT student_id, overall,
         ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY scored_at DESC) as rn
  FROM scores
)
SELECT st.name, ls.overall as latest, fs.overall as first_score,
       (ls.overall - fs.overall) as improvement
FROM students st
JOIN first_scores fs ON st.id = fs.student_id AND fs.rn = 1
JOIN last_scores  ls ON st.id = ls.student_id AND ls.rn = 1
WHERE ls.overall > fs.overall

-- Finding latest score per student:
WITH latest AS (
  SELECT DISTINCT ON (student_id) student_id, overall, scored_at
  FROM scores
  ORDER BY student_id, scored_at DESC
)
SELECT st.name, l.overall
FROM students st
JOIN latest l ON st.id = l.student_id

Schema:
{schema}

User question: {question}
"""

def question_to_sql(question: str) -> str:
    prompt = SQL_PROMPT.format(schema=get_schema(), question=question)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,       # deterministic SQL generation
        max_tokens=1024,
    )

    sql = response.choices[0].message.content.strip()

    # Strip markdown fences if model wraps it anyway
    if sql.startswith("```"):
        parts = sql.split("```")
        sql = parts[1] if len(parts) > 1 else sql
        if sql.lower().startswith("sql"):
            sql = sql[3:]

    return sql.strip()

# ── Step 3: Run query via Supabase RPC ────────────────────────
def run_sql(sql: str) -> tuple:
    supabase = get_supabase_client()

    try:
        response = supabase.rpc("run_query", {"query": sql}).execute()
    except Exception as e:
        # Supabase wraps DB errors — extract the message cleanly
        raise RuntimeError(f"Database error: {str(e)}") from e

    raw = response.data

    # Supabase RPC error comes back as a dict with 'message' key
    if isinstance(raw, dict) and "message" in raw:
        raise RuntimeError(f"SQL error: {raw['message']} (hint: {raw.get('hint', 'none')})")

    if not raw:
        return [], []

    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            return [], []

    if not raw:
        return [], []

    columns = list(raw[0].keys())
    rows    = [list(r.values()) for r in raw]
    return columns, rows

# ── Step 4: Results → plain English (Groq) ────────────────────
ANSWER_PROMPT = """You are a helpful assistant for a soft skills trainer.
The trainer asked: "{question}"

The database returned:
Columns: {columns}
Data: {rows}

Write a clear, direct answer in 2-4 sentences maximum.
Focus only on what the trainer needs to know — no filler, no repetition.
If data is empty, say clearly that no matching records were found.
"""

def results_to_answer(question: str, columns: list, rows: list) -> str:
    prompt = ANSWER_PROMPT.format(
        question=question,
        columns=columns,
        rows=rows[:20]   # cap at 20 rows to stay within token limits
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=256,
    )

    return response.choices[0].message.content.strip()

# ── Main pipeline ─────────────────────────────────────────────
def ask(question: str) -> dict:
    print(f"\nQuestion: {question}")

    try:
        sql = question_to_sql(question)
        print(f"SQL: {sql}")

        # Block mutating queries
        forbidden = ["insert", "update", "delete", "drop", "truncate", "alter"]
        if any(word in sql.lower().split() for word in forbidden):
            raise ValueError("Query contains a disallowed mutating statement.")

        try:
            columns, rows = run_sql(sql)
        except RuntimeError as db_err:
            # DB error — ask LLM to retry with a simpler query
            print(f"DB error on first attempt: {db_err}. Retrying with simplified prompt...")
            retry_prompt = (
                f"The previous query failed with: {db_err}\n"
                f"Rewrite a simpler query for: {question}\n"
                f"Use only basic JOINs and CTEs. No LATERAL, no LAG in WHERE, no score_id joins.\n"
                f"Schema: {get_schema()}"
            )
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": retry_prompt}],
                temperature=0,
                max_tokens=512,
            )
            sql = response.choices[0].message.content.strip()
            if sql.startswith("```"):
                parts = sql.split("```")
                sql = parts[1] if len(parts) > 1 else sql
                if sql.lower().startswith("sql"):
                    sql = sql[3:]
            sql = sql.strip()
            print(f"Retry SQL: {sql}")
            columns, rows = run_sql(sql)

        print(f"Rows returned: {len(rows)}")
        answer = results_to_answer(question, columns, rows)
        print(f"Answer: {answer}")

        return {
            "question": question,
            "sql":      sql,
            "columns":  columns,
            "rows":     rows,
            "answer":   answer,
            "error":    None,
        }

    except Exception as e:
        error_msg = f"Could not process query: {str(e)}"
        print(f"Error: {error_msg}")
        return {
            "question": question,
            "sql":      None,
            "columns":  [],
            "rows":     [],
            "answer":   "I could not answer that question. Try rephrasing it — for example: 'show students whose latest score is higher than their first score'.",
            "error":    str(e),
        }

# ── Test ──────────────────────────────────────────────────────
if __name__ == "__main__":
    questions = [
        "Who improved the most overall?",
        "Which students have a communication score below 3?",
        "Who has the highest leadership score?",
        "Which session type produced the best results?",
        "How many sessions has each student attended?",
    ]
    for q in questions:
        result = ask(q)
        print(f"\n{'='*50}")
        print(f"Q: {result['question']}")
        print(f"A: {result['answer']}")