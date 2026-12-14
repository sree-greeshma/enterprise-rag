"""Extract searchable chunks with source and page metadata."""

import re
from pathlib import Path

from pypdf import PdfReader


def chunk_page(text: str, words_per_chunk: int) -> list[str]:
    """Pack complete sentences when they fit and split oversized sentences."""
    if words_per_chunk < 1:
        raise ValueError("words_per_chunk must be at least 1")

    text = " ".join(text.split())
    chunks = []
    current = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        words = sentence.split()
        if current and len(current) + len(words) > words_per_chunk:
            chunks.append(" ".join(current))
            current = []
        while len(words) > words_per_chunk:
            chunks.append(" ".join(words[:words_per_chunk]))
            words = words[words_per_chunk:]
        current.extend(words)
    if current:
        chunks.append(" ".join(current))
    return chunks


def load_pdf_chunks(pdf_path: str | Path, words_per_chunk: int = 40) -> list[dict[str, str | int]]:
    if words_per_chunk < 1:
        raise ValueError("words_per_chunk must be at least 1")

    path = Path(pdf_path)
    chunks = []
    for page_number, page in enumerate(PdfReader(path).pages, start=1):
        for text in chunk_page(page.extract_text() or "", words_per_chunk):
            chunks.append({
                "source": path.name,
                "page": page_number,
                "text": text,
            })
    return chunks
