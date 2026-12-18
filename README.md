# Ten practical Python projects

Each directory is independent. Start with Python 3.12 and follow the project's README for examples, data formats and limits. Demo data is fictional. Use local servers for private inputs.

| # | Project | What to try |
|---|---|---|
| 01 | [Metric Garden](metric-garden/) | Clean sales CSVs and explore trends by region |
| 02 | [Trace Lens](trace-lens/) | Find failed streams and compare first-chunk latency |
| 03 | [Query Compass](query-compass/) | Clarify an ambiguous sales question before generating SQL |
| 04 | [Retrieval Lab](retrieval-lab/) | Benchmark three retrieval strategies on 50 questions |
| 05 | [Approval Notes](approval-notes/) | Review MCP change requests in a separate terminal |
| 06 | [Pulse Watch](pulse-watch/) | Identify local CPU, memory and I/O activity |
| 07 | [Daybook API](daybook-api/) | Query personal metrics over a date range |
| 08 | [Rate Check](rate-check/) | Compare quotes with imported peers and estimate take-home pay |
| 09 | [Time Back](time-back/) | Model screen-time savings and goals |
| 10 | [Word Orbit](word-orbit/) | Generate a vector print from word frequencies |

## Quick start

```sh
git clone --single-branch --branch portfolio-projects https://github.com/amirhussain-dev/amirhussain-dev.git portfolio
cd portfolio
python3.12 -m venv .venv
source .venv/bin/activate
cd metric-garden
python -m pip install -r requirements.txt
python test_app.py
python -m streamlit run app.py --server.address 127.0.0.1
```

On Windows activate with .venv\\Scripts\\activate. For other dashboards substitute the directory name and use test.py. Retrieval Lab needs only the Python standard library. Daybook API and Approval Notes have separate server instructions.

## Verify the collection

From the root with the virtual environment active, run these commands in Bash.

```sh
python -m pip install $(printf ' -r %s' */requirements.txt)
bash check.sh
```
