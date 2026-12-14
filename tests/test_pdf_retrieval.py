import unittest
from unittest.mock import patch
from urllib.error import URLError

from pdf_chunks import chunk_page, load_pdf_chunks
from pdf_retrieval import PDF_PATH, answer_question, query_ans


class PdfRetrievalTests(unittest.TestCase):
    def test_ranks_best_match_first_and_skips_zero_scores(self):
        chunks = [
            {"text": "Record the dashboard status"},
            {"text": "Update the release ticket"},
            {"text": "Check the staging dashboard"},
        ]
        self.assertEqual(query_ans("Staging dashboard?", chunks), [chunks[2], chunks[0]])
        self.assertEqual(query_ans("parking?", chunks), [])

    def test_retrieved_chunk_preserves_actual_pdf_page(self):
        chunks = load_pdf_chunks(PDF_PATH)
        results = query_ans("staging dashboard", chunks)
        self.assertEqual(results[0]["source"], "staging-guide.pdf")
        self.assertEqual(results[0]["page"], 1)

    def test_chunking_keeps_complete_sentences_when_they_fit(self):
        chunks = load_pdf_chunks(PDF_PATH, words_per_chunk=12)
        self.assertTrue(chunks[0]["text"].endswith("ticket."))
        self.assertTrue(chunks[1]["text"].startswith("Record"))
        self.assertEqual([chunk["page"] for chunk in chunks[:2]], [1, 1])

    def test_chunking_handles_blank_text_and_oversized_sentences(self):
        self.assertEqual(chunk_page(" \n ", 2), [])
        self.assertEqual(chunk_page("One two three.", 2), ["One two", "three."])

    @patch("pdf_retrieval.load_pdf_chunks", return_value=[{"text": "Check the staging dashboard."}])
    @patch("pdf_retrieval.generate_answer")
    def test_no_match_skips_generation(self, generate, load_chunks):
        self.assertEqual(answer_question("cafeteria?")["status"], "no_match")
        generate.assert_not_called()

    @patch("pdf_retrieval.generate_answer")
    def test_abstention_and_model_failure_have_distinct_statuses(self, generate):
        generate.return_value = "INSUFFICIENT_EVIDENCE."
        self.assertEqual(answer_question("dashboard time?")["status"], "insufficient_evidence")
        generate.side_effect = URLError("offline")
        self.assertEqual(answer_question("dashboard?")["status"], "model_error")
