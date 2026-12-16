"""Tests hors ligne du point d'entrée : une collecte complète avec réponses simulées."""

import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fixtures import FIXTURE_PAGE, REMOTIVE_PAYLOAD, make_posting
import main
from modele import AggregatedOffer, SourceRecord


class MainTests(unittest.TestCase):
    def run_main(self, folder: str, *args: str) -> str:
        output = io.StringIO()
        cache = str(Path(folder) / "cache")
        with (
            patch("guichet.fetch_url", return_value=FIXTURE_PAGE.encode("utf-8")),
            patch("guichet.time.sleep"),
            patch("fiches.fetch_url", return_value=make_posting().encode("utf-8")) as postings,
            patch("fiches.time.sleep"),
            patch("main.load_remotive_payload", return_value=REMOTIVE_PAYLOAD) as remotive,
            patch("main.collect_other_sources", return_value=([], [], {})),  # hors ligne : pas de Jobicy ni de pages carrières
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            main.main(["--cache-fiches", cache, *args])
        self.remotive = remotive
        self.postings = postings
        return output.getvalue()

    def test_full_run_writes_results_and_sample(self) -> None:
        with TemporaryDirectory() as folder:
            result_path = Path(folder) / "offres.json"
            sample_path = Path(folder) / "echantillon.json"
            text = self.run_main(folder, "--sortie", str(result_path), "--echantillon", str(sample_path))
            document = json.loads(result_path.read_text(encoding="utf-8"))
            sample = json.loads(sample_path.read_text(encoding="utf-8"))

        # 3 offres Guichet-Emplois + 2 offres Remotive des catégories TI
        self.assertEqual(document["offer_count"], 5)
        self.assertEqual(document["guichet_searches"][0]["collected"], 3)
        self.assertEqual(document["guichet_searches"][0]["announced_total"], 3)
        self.assertEqual(document["summary"]["offers_by_source"], {"Guichet-Emplois": 3, "Remotive": 2})
        self.assertEqual(document["remotive_total_in_api"], 3)
        # l'échantillon garde toutes les sources (relisible avec --depuis)
        self.assertEqual(sorted({o["source_records"][0]["source"] for o in sample["offers"]}), ["Guichet-Emplois", "Remotive"])
        self.assertEqual(len(sample["offers"]), 5)
        self.assertEqual(set(document["sources"]), {"Guichet-Emplois", "Remotive", "Jobicy", "Greenhouse", "Lever"})
        self.assertIn("5 offres uniques", text)

    def test_posting_details_reach_the_offers(self) -> None:
        with TemporaryDirectory() as folder:
            result_path = Path(folder) / "offres.json"
            self.run_main(folder, "--sortie", str(result_path))
            document = json.loads(result_path.read_text(encoding="utf-8"))

        self.assertEqual(self.postings.call_count, 3)
        self.assertEqual(document["postings"]["downloaded"], 3)
        first = document["offers"][0]
        self.assertEqual(first["expires_at"], "2026-12-07")
        self.assertEqual(first["experience"], "5 ans ou plus")
        self.assertEqual(len(first["tasks"]), 2)
        self.assertEqual(document["summary"]["filled_fields"]["expires_at"], 3)

    def test_without_postings_and_without_save(self) -> None:
        with TemporaryDirectory() as folder:
            result_path = Path(folder) / "offres.json"
            text = self.run_main(
                folder, "--sans-fiches", "--sans-sauvegarde", "--sans-remotive", "--sortie", str(result_path)
            )
            self.assertFalse(result_path.exists())

        self.remotive.assert_not_called()
        self.postings.assert_not_called()
        self.assertIn("3 offres uniques", text)


class ReadableErrorTests(unittest.TestCase):
    """Une source en panne : l'avertissement doit se comprendre sans connaître Python."""

    def test_network_errors_in_simple_words(self) -> None:
        refus = "Jobicy : <urlopen error [WinError 10061] Aucune connexion n'a pu être établie>"
        self.assertEqual(main.readable_error(refus),
                         "Jobicy : connexion impossible (Internet coupé, ou site en panne). Les autres sources continuent.")
        self.assertIn("délai dépassé", main.readable_error("Remotive : The read operation timed out"))
        self.assertIn("connexion impossible", main.readable_error("Levio (greenhouse) : <urlopen error [Errno 11001] getaddrinfo failed>"))

    def test_other_errors_are_kept(self) -> None:
        self.assertEqual(main.readable_error("Jobicy : HTTP Error 403: Forbidden"), "Jobicy : HTTP Error 403: Forbidden")


class EchantillonTests(unittest.TestCase):
    @staticmethod
    def offre(source: str, date: str, masse: bool = False) -> AggregatedOffer:
        record = SourceRecord(source=source, source_id=date, url="", title="Dev", source_data={"mass_poster": masse})
        return AggregatedOffer(title="Dev", employer="", location="", salary="", published_at=date, work_mode="",
                               job_type="", category="", tags=[], description="", stage_status="not_indicated",
                               stage_signals=[], search_terms=[], source_records=[record])

    def test_offres_recentes_de_chaque_source_sans_annonceur_de_masse(self) -> None:
        offres = [self.offre("Guichet-Emplois", f"2026-12-0{i}") for i in range(1, 5)]
        offres += [self.offre("Guichet-Emplois", "2026-12-09", masse=True), self.offre("Lever", "2026-11-01")]
        choisies = main.sample_offers(offres, per_source=2)
        self.assertEqual([(o.source_records[0].source, o.published_at) for o in choisies],
                         [("Guichet-Emplois", "2026-12-04"), ("Guichet-Emplois", "2026-12-03"), ("Lever", "2026-11-01")])

if __name__ == "__main__":
    unittest.main()
