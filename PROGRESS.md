## Dec 7, 2026

- Added a synthetic incident handoff document to the RAG corpus.
- Ran ingestion and verified that it returned records for source lines 1 and 3.
- Next: learn how `ingest.py` assigns line numbers and builds each record.

## Dec 14, 2026

- Finished the local interview demo with sentence-aware PDF chunking, keyword ranking, and Qwen generation through Ollama.
- Added a Django question form that shows the exact source passage and links to the cited PDF page.
- Passed all 12 automated tests. Live HTTP checks passed for the question form, source PDF, cited answer, unsupported time question, unrelated question, and blank input.
- In one local run, the first generated answer took 33.82 seconds, the next model request took 1.14 seconds, and the unrelated question took 0.05 seconds.
