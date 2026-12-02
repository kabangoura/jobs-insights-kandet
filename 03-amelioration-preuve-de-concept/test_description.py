"""Description lisible : paragraphes et listes gardés pour la fiche détaillée (2 décembre 2026)."""

import re
import unittest

from competences import find_skills, find_technologies
from interface import TEMPLATE_FILE, offer_to_row
from texte import plain_text, readable_text
from test_interface_suivi import offer

TEMPLATE = TEMPLATE_FILE.read_text(encoding="utf-8")

# Forme réelle d'une description Greenhouse ou Jobicy (raccourcie).
HTML = """<h3>Who we are</h3>
<p>We build web
apps for clients.</p>
<p><strong>Requirements:</strong></p>
<ul><li>3 years with <b>Python</b> and SQL</li><li>Git</li></ul>
<p>Salary: <span>$70,000</span>—<span>$90,000</span></p>"""


class ReadableTextTests(unittest.TestCase):
    def test_paragraphs_and_lists_are_kept(self) -> None:
        self.assertEqual(readable_text(HTML).split("\n"), [
            "Who we are",
            "We build web apps for clients.",  # un retour de ligne dans le texte HTML n'est qu'une espace
            "Requirements:",
            "• 3 years with Python and SQL",
            "• Git",
            "Salary: $70,000—$90,000",
        ])

    def test_double_encoded_html(self) -> None:
        # Greenhouse envoie du HTML échappé (&lt;p&gt;) : deux lectures.
        echappe = "&lt;p&gt;First&lt;/p&gt;&lt;ul&gt;&lt;li&gt;React&lt;/li&gt;&lt;/ul&gt;"
        self.assertEqual(readable_text(readable_text(echappe)), "First\n• React")

    def test_rules_find_the_same_things(self) -> None:
        # Vérifié aussi sur les vraies réponses en cache : 1 516 fiches et 185 annonces, mêmes résultats.
        for regle in (find_technologies, find_skills):
            self.assertEqual(regle(readable_text(HTML)), regle(plain_text(HTML)))


class FicheTests(unittest.TestCase):
    def test_description_is_in_the_page_data(self) -> None:
        o = offer(1)
        o.description = "Premier paragraphe.\n• Python"
        self.assertEqual(offer_to_row(o, 1)["description"], "Premier paragraphe.\n• Python")

    def test_offer_sheet_replaces_more_details(self) -> None:
        self.assertIn('d.append(element("summary", "", "Fiche détaillée"));', TEMPLATE)
        self.assertNotIn("Plus de détails", TEMPLATE)
        self.assertIn("d.open = dansCandidature;", TEMPLATE)  # ouverte d'office dans « Ma candidature »
        # Texte seulement : jamais de HTML venant d'une offre.
        fonction = re.search(r"function texteDescription.*?\n  }\n", TEMPLATE, re.S).group(0)
        self.assertNotIn("innerHTML", fonction)
        self.assertIn('element(intertitre ? "h4" : "p", "", ligne)', fonction)


class ClavierEtFiltresTests(unittest.TestCase):
    def test_filters_fold_on_every_screen_and_say_how_many_are_active(self) -> None:
        self.assertNotIn("e.preventDefault()", TEMPLATE)  # avant : impossible de replier sur grand écran
        self.assertIn("function majEtatPanneau()", TEMPLATE)
        self.assertIn('actif${actifs > 1 ? "s" : ""}', TEMPLATE)

    def test_focus_goes_to_the_title_of_the_open_step(self) -> None:
        for titre in ("titre-cv", "titre-pourmoi", "titre-candidature", "titre-suivi"):
            self.assertRegex(TEMPLATE, rf'<h2 id="{titre}"[^>]*tabindex="-1"')
        self.assertIn("$(titre).focus({ preventScroll: true });", TEMPLATE)


if __name__ == "__main__":
    unittest.main()
