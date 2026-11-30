"""Natural language -> validated SQL -> results -> plain-English answer."""
import os, re
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import text
from langchain_community.utilities import SQLDatabase
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.example_selectors import SemanticSimilarityExampleSelector
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from few_shots import FEW_SHOTS

load_dotenv()

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|truncate|create|grant|revoke|replace|"
    r"outfile|dumpfile|load_file|sleep|benchmark)\b", re.I)

SQL_PROMPT = ChatPromptTemplate.from_template("""You are a MySQL expert for a retail store.
Given the schema and similar solved examples, write ONE MySQL SELECT query that answers the question.

Rules:
- Use only tables and columns in the schema.
- Return ONLY the SQL. No markdown, no explanation.
- Read-only: SELECT statements only.
- Never use SELECT *; choose relevant columns.
- If the question is unanswerable from the schema, return exactly: UNANSWERABLE

Schema:
{schema}

Similar examples:
{examples}

Question: {question}
SQL:""")

ANSWER_PROMPT = ChatPromptTemplate.from_template("""You are a helpful retail analyst.
Question: {question}
SQL used: {sql}
Result (CSV, may be truncated):
{result}

Answer the question in 1-3 clear sentences for a store manager. If the result is empty, say no matching data was found.""")


class RetailQA:
    def __init__(self):
        uri = (f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
               f"@{os.getenv('DB_HOST','localhost')}:{os.getenv('DB_PORT','3306')}/{os.getenv('DB_NAME','retail_db')}")
        self.db = SQLDatabase.from_uri(uri, sample_rows_in_table_info=2)
        self.llm = ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), temperature=0)
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.selector = SemanticSimilarityExampleSelector.from_examples(
            FEW_SHOTS, embeddings, Chroma, k=3,
            input_keys=["question"], persist_directory="chroma_store")
        self.sql_chain = SQL_PROMPT | self.llm | StrOutputParser()
        self.answer_chain = ANSWER_PROMPT | self.llm | StrOutputParser()

    @staticmethod
    def clean_sql(raw: str) -> str:
        sql = re.sub(r"```(?:sql)?", "", raw, flags=re.I).replace("```", "").strip()
        return sql.rstrip(";").strip()

    @staticmethod
    def validate_sql(sql: str, max_rows: int = 200) -> str:
        if sql == "UNANSWERABLE":
            raise ValueError("That question can't be answered from the available data.")
        if ";" in sql:
            raise ValueError("Multiple statements are not allowed.")
        if not re.match(r"^\s*(select|with)\b", sql, re.I):
            raise ValueError("Only SELECT queries are allowed.")
        if FORBIDDEN.search(sql):
            raise ValueError("Query contains a forbidden keyword.")
        if not re.search(r"\blimit\b", sql, re.I):
            sql += f" LIMIT {max_rows}"
        return sql

    def generate_sql(self, question: str) -> str:
        shots = self.selector.select_examples({"question": question})
        examples = "\n\n".join(f"Q: {s['question']}\nSQL: {s['sql']}" for s in shots)
        raw = self.sql_chain.invoke({
            "schema": self.db.get_table_info(), "examples": examples, "question": question})
        return self.validate_sql(self.clean_sql(raw))

    def ask(self, question: str, retries: int = 1) -> dict:
        sql, error = "", None
        for attempt in range(retries + 1):
            try:
                q = question if attempt == 0 else f"{question}\n(Previous SQL failed: {error}. Fix it.)"
                sql = self.generate_sql(q)
                with self.db._engine.connect() as conn:
                    df = pd.read_sql(text(sql), conn)
                answer = self.answer_chain.invoke({
                    "question": question, "sql": sql, "result": df.head(30).to_csv(index=False)})
                return {"question": question, "sql": sql, "data": df, "answer": answer, "error": None}
            except ValueError as e:        # validation failure: don't retry
                return {"question": question, "sql": sql, "data": None, "answer": None, "error": str(e)}
            except Exception as e:         # DB/LLM error: retry once with feedback
                error = str(e).split("\n")[0]
        return {"question": question, "sql": sql, "data": None, "answer": None, "error": error}
