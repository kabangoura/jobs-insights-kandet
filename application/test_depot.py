"""Le dépôt ne publie jamais un CV, une lettre ou un fichier personnel (consignes, section 6).

Le test demande à Git lui-même ce qu'il ignore. Il est sauté si Git n'est pas installé, ou si le
dossier n'est pas un dépôt Git (par exemple, un ZIP téléchargé depuis GitHub).
"""

from pathlib import Path
import shutil
import subprocess
import unittest

RACINE = Path(__file__).resolve().parents[1]
DANS_UN_DEPOT = bool(shutil.which("git")) and (RACINE / ".git").exists()


@unittest.skipUnless(DANS_UN_DEPOT, "Git n'est pas installé ou le dossier n'est pas un dépôt Git : test sauté")
class DepotTests(unittest.TestCase):
    def ignored(self, chemin: str) -> bool:
        # check-ignore répond 0 si le fichier est ignoré, 1 sinon (le fichier n'a pas besoin d'exister).
        return subprocess.run(["git", "check-ignore", "-q", "--no-index", chemin], cwd=RACINE).returncode == 0

    def test_personal_files_are_never_published(self) -> None:
        for chemin in ("personnel/mon-cv.pdf", "personnel/ma-lettre.docx", "personnel/notes.txt",
                       "personnel/cv.md", "application/mon-cv.docx",
                       "application/cv.pdf", "rapport-nouveautes.md"):
            with self.subTest(chemin=chemin):
                self.assertTrue(self.ignored(chemin))

    def test_only_the_course_instructions_pdf_is_published(self) -> None:
        self.assertFalse(self.ignored("docs/consignes-projet-final-420-SV2-OQ.pdf"))
        self.assertTrue(self.ignored("docs/autre-document.pdf"))

    def test_fictional_examples_stay_in_the_repository(self) -> None:
        self.assertFalse(self.ignored("application/cv-exemple.txt"))
        self.assertFalse(self.ignored("application/lettre-exemple.txt"))
        self.assertFalse(self.ignored("application/cv-exemple.pdf"))
        self.assertTrue(self.ignored("application/autre-cv.pdf"))


if __name__ == "__main__":
    unittest.main()
