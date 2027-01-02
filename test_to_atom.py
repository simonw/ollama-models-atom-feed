import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup
from click.testing import CliRunner

from to_atom import create_base_feed_and_entries, html_to_atom


class FeedParsingTests(unittest.TestCase):
    def test_current_search_card(self):
        soup = BeautifulSoup("""
        <a href="/library/example">
          <h2 title="example"><span>example</span></h2>
          <span title="Updated December 22, 2026">1w</span>
          <span>vision</span><p>Example description</p>
        </a>
        """, "lxml")
        _, entries = create_base_feed_and_entries(soup, "https://ollama.com/search?o=newest")
        self.assertEqual(len(entries), 1)
        updated, entry = entries[0]
        self.assertEqual(updated, datetime(2026, 12, 22, tzinfo=timezone.utc))
        self.assertEqual(entry.findtext("title"), "example")
        self.assertEqual(entry.findtext("id"), "https://ollama.com/library/example")
        self.assertEqual(entry.findtext("summary"), "Example description")
        self.assertEqual(entry.find("category").get("term"), "vision")

    def test_empty_page_does_not_overwrite_existing_feeds(self):
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as directory:
            previous = os.getcwd()
            try:
                os.chdir(directory)
                full = Path("atom.xml")
                recent = Path("atom-recent-20.xml")
                full.write_text("existing full feed", encoding="utf-8")
                recent.write_text("existing recent feed", encoding="utf-8")
                with patch("to_atom.requests.get") as get:
                    get.return_value.text = "<html><body>No models</body></html>"
                    result = runner.invoke(html_to_atom, ["https://ollama.com/search"])
                self.assertNotEqual(result.exit_code, 0)
                self.assertIn("No models found", result.output)
                self.assertEqual(full.read_text(encoding="utf-8"), "existing full feed")
                self.assertEqual(recent.read_text(encoding="utf-8"), "existing recent feed")
            finally:
                os.chdir(previous)

    def test_legacy_search_card(self):
        soup = BeautifulSoup("""
        <li x-test-model>
          <a href="/library/old"><span x-test-search-response-title>old</span></a>
          <span class="flex items-center" title="Mar 13, 2025 12:39 PM UTC"></span>
          <span x-test-size>8b</span>
        </li>
        """, "lxml")
        _, entries = create_base_feed_and_entries(soup, "https://ollama.com/search")
        updated, entry = entries[0]
        self.assertEqual(updated, datetime(2025, 3, 13, 12, 39, tzinfo=timezone.utc))
        self.assertEqual(entry.findtext("title"), "old")
        self.assertEqual(entry.find("category").get("term"), "8b")


if __name__ == "__main__":
    unittest.main()
