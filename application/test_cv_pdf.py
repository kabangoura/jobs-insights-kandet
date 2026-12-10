"""Lecture d'un CV en PDF (fichier, ligne de commande et serveur local).

cv-exemple.pdf est cv-exemple.txt imprimé en PDF par Edge : un CV fictif, comme un vrai.
"""

import http.client
import io
import json
from pathlib import Path
import threading
import unittest

from candidature import build_profile, read_cv, read_pdf

try:
    from pypdf import PdfWriter
except ImportError:  # pypdf absent : ces tests ne peuvent pas tourner
    PdfWriter = None

DOSSIER = Path(__file__).resolve().parent
CV_PDF = DOSSIER / "cv-exemple.pdf"
CV_TXT = DOSSIER / "cv-exemple.txt"


def pdf_sans_texte() -> bytes:
    """Une page blanche : comme un CV numérisé (une image), il n'y a aucun texte à lire."""
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    sortie = io.BytesIO()
    writer.write(sortie)
    return sortie.getvalue()


@unittest.skipIf(PdfWriter is None, "pypdf n'est pas installé (pip install pypdf)")
class LecturePdfTests(unittest.TestCase):
    def test_pdf_gives_the_same_profile_as_the_text_version(self) -> None:
        texte = read_cv(CV_PDF)
        self.assertTrue(texte.startswith("Camille Exemple"))
        self.assertEqual(build_profile(texte), build_profile(read_cv(CV_TXT)))

    def test_ligatures_become_letters(self) -> None:
        # Edge imprime « fi » avec une seule lettre spéciale (ﬁ) : elle doit redevenir « fi ».
        texte = read_cv(CV_PDF)
        self.assertIn("CV fictif", texte)
        self.assertNotIn("ﬁ", texte)

    def test_pdf_without_text_is_explained(self) -> None:
        with self.assertRaisesRegex(ValueError, "ne contient pas de texte"):
            read_pdf(pdf_sans_texte())

    def test_broken_or_huge_files_are_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "pas un PDF lisible"):
            read_pdf(b"%PDF-1.4 pas vraiment un PDF")
        with self.assertRaisesRegex(ValueError, "trop gros"):
            read_pdf(b"0" * 10_000_001)


class RechercheDeStageTests(unittest.TestCase):
    def test_sentence_cut_by_a_line_break(self) -> None:
        # Cas réel d'un PDF : la phrase est coupée à la fin de la ligne.
        profil = build_profile("Finissant en informatique. À la recherche\nd'un stage en développement Web.")
        self.assertTrue(profil.wants_stage)

    def test_sentence_ends_before_the_word_stage(self) -> None:
        profil = build_profile("Je recherche un emploi. Stage terminé en 2025 chez Exemple inc.")
        self.assertFalse(profil.wants_stage)


@unittest.skipIf(PdfWriter is None, "pypdf n'est pas installé (pip install pypdf)")
class ServeurPdfTests(unittest.TestCase):
    def setUp(self) -> None:
        from serveur import creer_serveur

        self.serveur, _ = creer_serveur(0, ["python", "-c", "pass"], DOSSIER, DOSSIER / "absent.html")
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()

    def tearDown(self) -> None:
        self.serveur.shutdown()
        self.serveur.server_close()

    def envoyer(self, corps: bytes, en_tetes: dict[str, str] | None = None) -> tuple[int, dict]:
        connexion = http.client.HTTPConnection("127.0.0.1", self.serveur.server_address[1], timeout=10)
        connexion.request("POST", "/api/texte-pdf", body=corps,
                          headers={"X-Jobs-Insights": "1", "Content-Type": "application/pdf"} if en_tetes is None else en_tetes)
        reponse = connexion.getresponse()
        resultat = reponse.status, json.loads(reponse.read() or b"{}")
        connexion.close()
        return resultat

    def test_page_gets_the_text_of_the_pdf(self) -> None:
        statut, donnees = self.envoyer(CV_PDF.read_bytes())
        self.assertEqual(statut, 200)
        self.assertEqual(donnees["texte"], read_cv(CV_PDF))

    def test_another_site_cannot_send_a_file(self) -> None:
        statut, _ = self.envoyer(CV_PDF.read_bytes(), {"Content-Type": "application/pdf"})
        self.assertEqual(statut, 403)

    def test_errors_are_explained(self) -> None:
        self.assertEqual(self.envoyer(b"")[0], 400)
        statut, donnees = self.envoyer(pdf_sans_texte())
        self.assertEqual(statut, 422)
        self.assertIn("ne contient pas de texte", donnees["erreur"])

    def test_nothing_is_written_in_the_folder(self) -> None:
        avant = sorted(p.name for p in DOSSIER.iterdir())
        self.envoyer(CV_PDF.read_bytes())
        self.assertEqual(sorted(p.name for p in DOSSIER.iterdir()), avant)


if __name__ == "__main__":
    unittest.main()
