# Query Compass

Python 3.12 · pip install -r requirements.txt · python test.py · streamlit run app.py

Try “top 2 products by revenue in 2026” or “monthly sales”. Sales requires clarification between revenue, units and order count. Review the form before generating SQL. A deterministic English vocabulary parser handles one measure, one grouping, one year and an optional top N. It does not infer arbitrary predicates. No model or API key is needed.

SQLite runs the sample in memory. PostgreSQL output targets orders(ordered_at date, region text, product text, amount numeric, units integer). Pass the query and parameters separately to a read-only psycopg cursor. PostgreSQL is an export target only.
