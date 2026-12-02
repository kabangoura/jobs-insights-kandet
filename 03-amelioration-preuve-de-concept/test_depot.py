"""Le dépôt ne publie jamais un CV, une lettre ou un fichier personnel (consignes, section 6).

Le test demande à Git lui-même ce qu'il ignore. Si Git n'est pas installé, il est sauté.
"""

from pathlib import Path
import shutil
import subprocess
import unittest

RACINE = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("git"), "Git n'est pas installé : test sauté")
class DepotTests(unittest.TestCase):
    def ignored(self, chemin: str) -> bool:
        # check-ignore répond 0 si le fichier est ignoré, 1 sinon (le fichier n'a pas besoin d'exister).
        return subprocess.run(["git", "check-ignore", "-q", "--no-index", chemin], cwd=RACINE).returncode == 0

    def test_personal_files_are_never_published(self) -> None:
        for chemin in ("personnel/mon-cv.pdf", "personnel/ma-lettre.docx", "personnel/notes.txt",
                       "personnel/cv.md", "03-amelioration-preuve-de-concept/mon-cv.docx",
                       "03-amelioration-preuve-de-concept/cv.pdf", "rapport-nouveautes.md"):
            with self.subTest(chemin=chemin):
                self.assertTrue(self.ignored(chemin))

    def test_only_the_course_instructions_pdf_is_published(self) -> None:
        self.assertFalse(self.ignored("docs/consignes-projet-final-420-SV2-OQ.pdf"))
        self.assertTrue(self.ignored("docs/autre-document.pdf"))

    def test_fictional_examples_stay_in_the_repository(self) -> None:
        self.assertFalse(self.ignored("03-amelioration-preuve-de-concept/cv-exemple.txt"))
        self.assertFalse(self.ignored("03-amelioration-preuve-de-concept/lettre-exemple.txt"))
        self.assertFalse(self.ignored("03-amelioration-preuve-de-concept/cv-exemple.pdf"))
        self.assertTrue(self.ignored("03-amelioration-preuve-de-concept/autre-cv.pdf"))


if __name__ == "__main__":
    unittest.main()
