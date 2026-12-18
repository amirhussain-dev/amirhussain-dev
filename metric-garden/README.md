# Metric Garden

Explore a UTF-8 CSV on your own machine with Python 3.12. From this directory run

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m streamlit run app.py --server.address 127.0.0.1

On Windows use .venv\Scripts\activate instead of source. Run python test_app.py for regression checks.

Start with the included fictional Bangladesh retail data. Choose an additive numeric column, optionally a date (prefer YYYY-MM-DD, timestamps normalized to UTC) and a category. Use one currency per dataset. Currency symbols and thousands separators are stripped without conversion. Blank rows are removed. Duplicate removal is optional because identical purchases may be legitimate. Missing chart periods have no observations. Weekly labels indicate week ending Monday. Top groups are ranked by sum.

Files are processed in server memory. Use a local server for sensitive files. Treat downloaded CSV as data and disable formula evaluation when importing untrusted text into spreadsheet software.
