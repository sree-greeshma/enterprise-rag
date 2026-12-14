# Enterprise RAG Knowledge Assistant

A local Django and command-line demo that reads a synthetic PDF, ranks passages by keyword overlap, and asks Qwen through Ollama to answer from the top passage. The web page shows the excerpt and links to the cited PDF page.

## Run on Windows

From this folder, using Python 3.11 or later:

```powershell
py -m pip install -r requirements.txt
py -m unittest discover -s tests -v
py -m django runserver 127.0.0.1:8000 --settings=demo_web.settings --noreload
```

Open <http://127.0.0.1:8000/>. To use the terminal version, run `py pdf_retrieval.py`.

Start Ollama before asking a question. Run `ollama pull qwen2.5:1.5b` once to download the model. Check model availability with `(Invoke-RestMethod http://127.0.0.1:11434/api/tags).models.name`.

## Interview walkthrough

1. Ask **What should I check before handing over the ticket?** Expect the staging dashboard and a citation to `staging-guide.pdf`, page 1. Open that page to check the claim.
2. Ask **What exact clock time should I check the staging dashboard?** The passage describes when to check relative to handover but provides no clock time. Expect the model to abstain.
3. Ask **cafeteria?** Expect no keyword result. The application returns the fallback before making a model request.
4. Submit a blank question. Expect a prompt to enter a question.

The flow is PDF → page text → chunks and metadata → keyword ranking → one passage and question → Ollama/Qwen → answer and page citation.

Explain the design choices. Chunking keeps original page numbers and packs complete sentences where they fit. A sentence longer than the budget is split into word groups. The punctuation rule can mishandle abbreviations. Keyword scores count distinct shared words. A tie retains PDF order. Exact wording can favor keyword search and paraphrases can rank too low. Citations identify the evidence passed to Qwen. A reviewer still checks that the passage supports the answer. The demo searches one synthetic PDF and uses the top match.

For a follow-up, explain how you would compare embeddings and keywords on the same labeled questions at the same top-k, then check answer support separately. To debug a wrong answer, inspect the retrieved chunk first and then compare the claim with that chunk.
