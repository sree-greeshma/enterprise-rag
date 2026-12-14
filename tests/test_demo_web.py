import os
import unittest
from unittest.mock import patch

import django
from django.test import Client


class DemoWebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "demo_web.settings")
        django.setup()

    def setUp(self):
        self.client = Client()

    @patch("demo_web.urls.answer_question")
    def test_form_validation_skips_model(self, answer):
        response = self.client.post("/", {"question": "   "}, HTTP_HOST="localhost")
        self.assertContainsText(response, "This field is required.")
        answer.assert_not_called()

    @patch("pdf_retrieval.generate_answer", return_value="Check the staging dashboard.")
    def test_answer_displays_quote_and_page_link(self, generate):
        response = self.client.post("/", {"question": "staging dashboard?"}, HTTP_HOST="localhost")
        self.assertContainsText(response, "Check the staging dashboard.")
        self.assertContainsText(response, "/source/#page=1")
        self.assertContainsText(response, "before handing over the ticket")
        generate.assert_called_once()

    def test_source_route_serves_the_pdf(self):
        response = self.client.get("/source/", HTTP_HOST="localhost")
        try:
            self.assertEqual(response["Content-Type"], "application/pdf")
            self.assertTrue(next(iter(response.streaming_content)).startswith(b"%PDF-"))
        finally:
            response.close()

    def assertContainsText(self, response, text):
        self.assertEqual(response.status_code, 200)
        self.assertIn(text, response.content.decode())
