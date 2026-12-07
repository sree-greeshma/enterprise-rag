from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ingest import load_passages


class LoadPassagesTests(unittest.TestCase):
    def test_trims_text_preserves_line_numbers_and_sorts_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "b.txt").write_text("Second file", encoding="utf-8")
            (root / "a.txt").write_text("   \n  First file  \n", encoding="utf-8")
            (root / "ignored.md").write_text("Skip me", encoding="utf-8")

            self.assertEqual(load_passages(root), [
                {"source": "a.txt", "line": 2, "text": "First file"},
                {"source": "b.txt", "line": 1, "text": "Second file"},
            ])

    def test_empty_directory_returns_no_passages(self):
        with TemporaryDirectory() as directory:
            self.assertEqual(load_passages(Path(directory)), [])

    def test_blank_document_returns_no_passages(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "blank.txt").write_text(" \n\t\n", encoding="utf-8")
            self.assertEqual(load_passages(root), [])
