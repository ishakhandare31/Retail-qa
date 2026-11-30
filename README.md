# LLM-Powered Retail Q&A System

Ask questions about inventory, sales and discounts in plain English. Gemini turns them into MySQL queries, and a Streamlit UI shows the answer, the SQL and the data.

**Stack:** Python, Google Gemini, LangChain, ChromaDB, Hugging Face embeddings, MySQL, Streamlit

## How it works
1. The question is embedded (`all-MiniLM-L6-v2`) and the 3 most similar solved examples are fetched from ChromaDB (semantic few-shot retrieval).
2. Gemini gets the live schema, those examples and the question, and returns one SQL query.
3. The SQL is validated: SELECT/WITH only, single statement, forbidden keywords blocked, auto `LIMIT`.
4. It runs on MySQL through a **read-only user**. On error, the model retries once with the error message.
5. Gemini summarises the result in plain English.

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env        # add GOOGLE_API_KEY and DB credentials
python seed.py              # creates retail_db + sample data + read-only user
streamlit run app.py
python eval.py              # execution-accuracy benchmark
```

## Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit UI |
| `sql_chain.py` | Retrieval, prompting, SQL validation, execution |
| `few_shots.py` | Example question/SQL pairs |
| `schema.sql`, `seed.py` | Schema, read-only user, sample data |
| `eval.py` | Gold-SQL accuracy test |

## Adding accuracy
Add more pairs to `few_shots.py` for questions that fail in `eval.py`, then delete the `chroma_store/` folder so it re-indexes.
