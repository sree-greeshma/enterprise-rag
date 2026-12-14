import json
import re
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from pdf_chunks import load_pdf_chunks

PDF_PATH = Path(__file__).resolve().parent / "corpus" / "staging-guide.pdf"
NO_ANSWER = "I couldn't find an answer in the available documents."
MODEL_ERROR = "Ollama is unavailable or the model could not respond. Check that Ollama is running and qwen2.5:1.5b is installed."


def query_ans(question, chunks):
    query_words = set(re.findall(r"\w+", question.lower()))
    matches = []
    for chunk in chunks:
        chunk_words = set(re.findall(r"\w+", chunk["text"].lower()))
        score = len(query_words & chunk_words)
        if score:
            matches.append((score, chunk))

    matches.sort(key=lambda match: match[0], reverse=True)
    return [chunk for score, chunk in matches]


def generate_answer(question, passage_text):
    prompt = (
        "Answer using only the passage below. "
        "If the passage does not answer the question, "
        "reply exactly INSUFFICIENT_EVIDENCE.\n\n"
        f"Passage:\n{passage_text}\n\n"
        f"Question: {question}"
    )

    payload = {
        "model": "qwen2.5:1.5b",
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    }

    request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=120) as response:
        result = json.load(response)

    return result["response"].strip()

def answer_question(question):
    results = query_ans(question, load_pdf_chunks(PDF_PATH, words_per_chunk=12))
    if not results:
        return {"status": "no_match", "answer": NO_ANSWER}

    chunk = results[0]
    try:
        answer = generate_answer(question, chunk["text"])
    except (URLError, TimeoutError, ValueError, KeyError, AttributeError):
        return {"status": "model_error", "answer": MODEL_ERROR}

    if not answer or answer.rstrip(".").strip().upper() == "INSUFFICIENT_EVIDENCE":
        return {"status": "insufficient_evidence", "answer": NO_ANSWER}

    return {"status": "answered", "answer": answer, "chunk": chunk}


def main():
    question = input("Enter question: ").strip()
    if not question:
        print("Enter a question to search the PDF.")
        return 0

    result = answer_question(question)
    print(result["answer"])
    if result["status"] == "answered":
        chunk = result["chunk"]
        print(f'Source: {chunk["source"]}, page {chunk["page"]}')
    return 1 if result["status"] == "model_error" else 0


if __name__ == "__main__":
    raise SystemExit(main())
