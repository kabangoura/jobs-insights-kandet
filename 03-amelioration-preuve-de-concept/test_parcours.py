"""La page est un parcours en 5 étapes (projet final, lot 2)."""

import re
import unittest

from interface import TEMPLATE_FILE, build_html
from test_interface_suivi import offer

TEMPLATE = TEMPLATE_FILE.read_text(encoding="utf-8")


class ParcoursTests(unittest.TestCase):
    def test_five_steps_in_order(self) -> None:
        nav = re.search(r'<nav class="etapes".*?</nav>', TEMPLATE, re.S).group(0)
        etapes = re.findall(r'data-vue="(\w+)"[^>]*>([^<]+)</button>', nav)
        self.assertEqual(etapes, [("liste", "Offres"), ("profil", "Mon profil"), ("pourmoi", "Offres pour moi"),
                                  ("candidature", "Ma candidature"), ("suivi", "Mes candidatures")])
        # Chaque étape a sa vue, et l'adresse de la page la retrouve (#vue=…).
        vues = re.search(r"const VUES = \[([^\]]+)\]", TEMPLATE).group(1)
        for nom, _ in etapes:
            self.assertIn(f'"{nom}"', vues)

    def test_each_step_explains_what_to_do_when_empty(self) -> None:
        self.assertIn("Ajoutez d'abord votre CV dans l'étape « Mon profil »", TEMPLATE)
        self.assertIn("puis cliquez sur « Préparer ma candidature »", TEMPLATE)
        self.assertIn('data-aller="profil"', TEMPLATE)
        self.assertIn('data-aller="liste"', TEMPLATE)

    def test_profile_shows_what_was_understood_and_can_be_corrected(self) -> None:
        self.assertIn('<h3 id="titre-compris" hidden>Ce que la page a compris</h3>', TEMPLATE)
        self.assertIn('$("cv-texte").value = texte;', TEMPLATE)  # le texte lu reste modifiable

    def test_ranking_rules_are_explained(self) -> None:
        explication = re.search(r'<details class="explication">.*?</details>', TEMPLATE, re.S).group(0)
        for mot in ("55 points", "25 points", "20 points", "10 points", "on ne devine pas"):
            self.assertIn(mot, explication)

    def test_letter_is_a_step_not_a_dialog(self) -> None:
        self.assertNotIn("<dialog", TEMPLATE)
        self.assertIn('"Préparer ma candidature"', TEMPLATE)
        candidature = re.search(r'<section id="candidature".*?</section>', TEMPLATE, re.S).group(0)
        self.assertIn('id="lettre-verifier"', candidature)

    def test_page_is_complete(self) -> None:
        page = build_html([offer(1)], generated_on="2026-12-02")
        self.assertNotIn("{{", page)
        self.assertEqual(page.count("<nav"), 1)


if __name__ == "__main__":
    unittest.main()
