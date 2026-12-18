# Retrieval Lab

Python 3.12 standard library. Run python test.py and python lab.py. Ask a question with `python lab.py "What is the storage limit for Cedar?"`. The local extractive answerer quotes the best matching line and shows three sources. No external model is called.

Compare overlapping character windows, sentence lines with IDF-weighted keyword search, and sentence search augmented by character similarity and document-name boosts. The last strategy assumes meaningful filenames. The 50 synthetic paraphrases cover 10 fictional plans. Replace docs and questions.json together for your own corpus. Hit@3 checks answer text and source in the first three results. MRR@3 averages reciprocal rank with zero for misses. Answer contains checks the extracted line and source, not semantic correctness. Small synthetic scores do not predict real-world accuracy. Inspect evidence before relying on any answer.

The included workflow template can be copied to .github/workflows/retrieval.yml at the portfolio root for CI. The local test runs the same checks.
