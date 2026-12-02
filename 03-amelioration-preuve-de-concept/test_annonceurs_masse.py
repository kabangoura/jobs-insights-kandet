"""Annonceurs de masse (fiches.py) : un employeur avec plus de 30 annonces dans une collecte.

Cas réel du 1er décembre 2026 : Workada (via Talent.com) publiait 744 annonces sur le
Guichet-Emplois, une dizaine de titres répétés dans des centaines de villes.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fiches import MASS_POSTER_MIN, MASS_POSTER_NEW_POSTINGS, enrich_with_postings, mass_posters
from fixtures import make_posting
from interface import TEMPLATE_FILE, build_html
from modele import SourceRecord
from test_interface import embedded_rows, offer


def annonce(number: int, employer: str) -> SourceRecord:
    return SourceRecord(source="Guichet-Emplois", source_id=str(number), url=f"https://ge/{number}",
                        title="analyste en technologie de l'information", employer=employer, origin_site="Talent.com")


class MassPosterTests(unittest.TestCase):
    def test_threshold(self) -> None:
        records = [annonce(n, "Workada") for n in range(MASS_POSTER_MIN + 1)] + [annonce(500, "Levio")]
        self.assertEqual(mass_posters(records), {"workada": MASS_POSTER_MIN + 1})
        self.assertEqual(mass_posters(records[:MASS_POSTER_MIN]), {})  # 30 annonces : pas encore « de masse »

    def test_few_new_postings_per_collection_and_cache_always_read(self) -> None:
        records = [annonce(n, "Workada") for n in range(100)] + [annonce(n, "Levio") for n in range(500, 503)]
        with TemporaryDirectory() as folder:
            cache = Path(folder)
            for n in range(40):  # 40 fiches de Workada déjà en cache (collectes précédentes)
                (cache / f"{n}.html").write_text(make_posting(), encoding="utf-8")
            with patch("fiches.fetch_url", return_value=make_posting().encode("utf-8")) as fetch, \
                    patch("fiches.time.sleep"):
                summary = enrich_with_postings(records, cache)
        self.assertEqual(summary["from_cache"], 40)
        self.assertEqual(fetch.call_count, MASS_POSTER_NEW_POSTINGS + 3)  # 15 nouvelles de Workada + 3 de Levio
        self.assertEqual(summary["skipped_mass_poster"], 100 - 40 - MASS_POSTER_NEW_POSTINGS)
        self.assertEqual(records[0].source_data["mass_poster"], 100)
        self.assertNotIn("mass_poster", records[-1].source_data)


class PageTests(unittest.TestCase):
    def test_badge_and_checkbox_checked_by_default(self) -> None:
        item = offer(1)
        item.source_records[0].source_data["mass_poster"] = 744
        rows = embedded_rows(build_html([item, offer(2, original_title="Autre")], generated_on="2026-12-01"))
        self.assertEqual([row["masse"] for row in rows], [744, 0])
        template = TEMPLATE_FILE.read_text(encoding="utf-8")
        self.assertIn('<input type="checkbox" id="masquerMasse" checked> Masquer les annonceurs de masse', template)
        self.assertIn("annonces d'annonceurs de masse masquées", template)  # jamais caché en silence


if __name__ == "__main__":
    unittest.main()
