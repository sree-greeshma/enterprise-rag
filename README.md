# Enterprise RAG Knowledge Assistant

Day 1 scaffold for a local assistant that answers questions about synthetic internal procedures and cites its sources.

From this directory, with Python 3.11 or later:

    python ingest.py corpus
    python -m unittest discover -s tests -v

The first command emits one JSON record per nonblank text line, including the filename and original one-based line number. The sample corpus is fictional. The starter uses the Python standard library.

## Planned pipeline

1. Extract text with source and page metadata, then split it into passages.
2. Compare keyword retrieval with local vector retrieval on the same labeled questions.
3. Generate answers from retrieved evidence, link each citation to a passage, and abstain when evidence is missing.
4. Expose the flow through FastAPI and a local UI. Record retrieval quality, citation correctness, and latency.

The current pipeline ends at plain-text passage ingestion.
