# this includes chuncking,retreival and embeeding along with rag to llm

import json
from urllib.request import Request, urlopen

# Chuncking
chunks = [
    {
        "source": "staging-guide.pdf",
        "page": 2,
        "text": "Check the staging dashboard before handing over the ticket.",
    },
    {
        "source": "staging-guide.pdf",
        "page": 2,
        "text": "Record the dashboard status in the incident ticket.",
    },
]

# print(chunks[1]["page"])  # 2
match =[]
def query_ans(query_words):
    for chunk in chunks:
        chunk_words = set((chunk["text"].lower().split()))
        if query_words & chunk_words:
            match.append(chunk)
    
    return match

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

query = input("enter question:")
query_words = set(query.lower().split())
# print(query_ans(query_words))
results = query_ans(query_words)

if not results:
    print("I couldn't find an answer in the available documents.")
else:
    chunk = results[0]
    answer = generate_answer(query, chunk["text"])

    if answer == "INSUFFICIENT_EVIDENCE":
        print("I couldn't find an answer in the available documents.")
    else:
        print(answer)
        print(f'Source: {chunk["source"]}, page {chunk["page"]}')