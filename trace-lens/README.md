# Trace Lens

Python 3.12. Run `pip install -r requirements.txt`, `python test.py`, then `streamlit run app.py`. Upload a snapshot of your JSONL file. Times include consumer pauses. Quality is your scoring function's 0–1 rating. Unrated events are excluded from means.

```python
from telemetry import observe
with open("runs.jsonl","a") as log:
    for delta in observe(iter(["hello"," world"]), "local", log,
                         quality=lambda s: float("hello" in s), parent="task-7"):
        print(delta,end="")
```

Replace the iterable with a synchronous provider stream of text chunks. Use a separate log per process. Only metadata and exception class are saved by the wrapper. Use non-sensitive labels. Inspect failed calls with the status filter and look up related calls via parent ID.
