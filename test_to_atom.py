import unittest
from datetime import datetime, timezone

from bs4 import BeautifulSoup

from to_atom import create_base_feed_and_entries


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
