"""Une page du Guichet-Emplois qui ne répond pas (cas réel du 1er décembre 2026 : expiration de délai)."""

import unittest
from unittest.mock import patch

from fixtures import make_article, make_page
from guichet import PAGE_ATTEMPTS, fetch_guichet

PAGE_1 = make_page([make_article(n) for n in range(1, 4)], total=6).encode("utf-8")
PAGE_2 = make_page([make_article(n) for n in range(4, 7)], total=6).encode("utf-8")


class RetryTests(unittest.TestCase):
    def test_a_page_that_fails_once_is_tried_again(self) -> None:
        with patch("guichet.fetch_url", side_effect=[PAGE_1, TimeoutError("read timed out"), PAGE_2]), \
                patch("guichet.time.sleep") as sleep:
            records, summary = fetch_guichet()
        self.assertEqual(len(records), 6)
        self.assertEqual(summary["error"], "")
        self.assertIn(30, [call.args[0] for call in sleep.call_args_list])  # pause avant le nouvel essai

    def test_pages_already_read_are_kept_when_a_page_keeps_failing(self) -> None:
        failures = [TimeoutError("read timed out")] * PAGE_ATTEMPTS
        with patch("guichet.fetch_url", side_effect=[PAGE_1, *failures]), patch("guichet.time.sleep"):
            records, summary = fetch_guichet()
        self.assertEqual(len(records), 3)  # la page 1 n'est pas perdue
        self.assertEqual((summary["collected"], summary["pages_read"]), (3, 1))
        self.assertIn("page 2", summary["error"])


if __name__ == "__main__":
    unittest.main()
