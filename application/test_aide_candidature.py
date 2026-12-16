"""Aide à la candidature dans la page (interface_candidature.js), exécutée avec Node.js.

On vérifie surtout que rien n'est inventé :
- le CV adapté contient exactement les lignes du CV, seulement dans un autre ordre ;
- l'analyse donne les mêmes conseils que candidature.suggestions() en Python ;
- la lettre proposée ne cite du CV que des phrases qui y sont, et laisse des [zones] pour le reste ;
- le fichier Word fabriqué par la page se relit avec Python.
"""

from collections import Counter
from datetime import date
import json
import re
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
import zipfile

from candidature import _read_docx, build_profile, match_offer, read_cv, suggestions
from interface import CANDIDATURE_SCRIPT_FILE, CV_SCRIPT_FILE, browser_rules, build_html, offer_to_row
from lettre import check_letter
from test_interface_cv import CVS, OFFERS, offer

DOSSIER = Path(__file__).parent
AUJOURDHUI = "2026-12-09"

CV_SECTIONS = """Camille Exemple
Québec · camille@exemple.test

Profil
Finissante au DEC en informatique. À la recherche d'un stage en développement Web.

Compétences
Langages : Java, Python, SQL, JavaScript
Outils : Docker, Git, Linux

Expérience
• Commis, Épicerie Exemple, 2024 – 2025 : service à la clientèle.

Projets
• Site de recettes en React et Node.js, avec une API REST.
• Jeu de cartes en Java.

Formation
DEC en Techniques de l'informatique, Cégep Exemple

Langues : français, anglais
"""

OFFRES_AIDE = [
    *OFFERS,
    offer(20, title="Développeur Web junior", technologies=["JavaScript", "React", "Git", "Docker"], skills=["Développement Web"],
          tasks=["Développer des interfaces", "Corriger des bogues"], languages=["Bilingue"],
          experience="2 ans", experience_years_min=2.0, education="Baccalauréat en informatique",
          expires_at="2026-12-12", city="Québec", employer="Studio Exemple"),
    offer(21, technologies=["Python"], summary="Analyser des données avec Python.", original_url="https://example.test/o/21",
          expires_at="2026-12-09", languages=["Anglais"]),
]


def mots(texte: str) -> Counter:
    """Mots du texte, sans la ponctuation (dans une liste réordonnée, la virgule change de mot)."""
    return Counter(re.findall(r"[\w#+./@'’-]+", texte))


@unittest.skipUnless(shutil.which("node"), "Node.js n'est pas installé : aide à la candidature non testée")
class AideCandidatureTests(unittest.TestCase):
    def run_javascript(self, script: str, data: dict[str, object]) -> object:
        with TemporaryDirectory() as folder:
            (Path(folder) / "donnees.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            (Path(folder) / "essai.js").write_text(script, encoding="utf-8")
            result = subprocess.run(
                ["node", str(Path(folder) / "essai.js"), str(CANDIDATURE_SCRIPT_FILE), str(CV_SCRIPT_FILE),
                 str(Path(folder) / "donnees.json"), folder],
                capture_output=True, text=True, encoding="utf-8", timeout=60, check=True,
            )
        return json.loads(result.stdout)

    ENTETE = """
const { creerAideCandidature, fichierDocx } = require(process.argv[2]);
const { creerComparateur } = require(process.argv[3]);
const d = JSON.parse(require("fs").readFileSync(process.argv[4], "utf8"));
const a = creerAideCandidature(d.regles), c = creerComparateur(d.regles);
"""

    def adapter(self, cvs: dict[str, str], row: dict[str, object]) -> dict[str, dict[str, object]]:
        script = self.ENTETE + """
const sortie = {};
for (const [nom, texte] of Object.entries(d.cvs)) sortie[nom] = a.adapterCv(texte, d.offre);
console.log(JSON.stringify(sortie));
"""
        return self.run_javascript(script, {"regles": browser_rules(), "cvs": cvs, "offre": row})

    # --- CV adapté ------------------------------------------------------------------------
    def test_adapted_cv_only_reorders_the_cv(self) -> None:
        cvs = {
            "sections": CV_SECTIONS,
            "txt": read_cv(DOSSIER / "cv-exemple.txt"),
            "pdf": read_cv(DOSSIER / "cv-exemple.pdf"),
        }
        row = offer_to_row(OFFRES_AIDE[8], 1)
        resultats = self.adapter(cvs, row)
        for nom, texte in cvs.items():
            with self.subTest(cv=nom):
                r = resultats[nom]
                self.assertTrue(r["ok"], r)
                # Mêmes mots, même nombre de fois : rien d'ajouté, rien d'enlevé.
                self.assertEqual(mots(r["texte"]), mots(texte))
                self.assertTrue(r["changements"])

    def test_adapted_cv_puts_what_the_offer_asks_first(self) -> None:
        row = offer_to_row(OFFRES_AIDE[8], 1)  # JavaScript, React, Git, Docker
        r = self.adapter({"cv": CV_SECTIONS}, row)["cv"]
        texte = r["texte"]
        self.assertIn("Langages : JavaScript, Java, Python, SQL", texte)
        self.assertIn("Outils : Docker, Git, Linux", texte)
        # Le projet React passe avant le projet Java, et Projets avant Expérience (plus proche de l'offre).
        self.assertLess(texte.index("Site de recettes"), texte.index("Jeu de cartes"))
        self.assertLess(texte.index("\nProjets"), texte.index("\nExpérience"))
        self.assertLess(texte.index("\nCompétences"), texte.index("\nProjets"))
        self.assertTrue(texte.startswith("Camille Exemple\nQuébec"))  # l'en-tête reste en haut
        self.assertIn("Compétences", r["titres"])
        self.assertEqual(mots(texte), mots(CV_SECTIONS))

    def test_adapted_cv_from_a_real_pdf_layout(self) -> None:
        # Mise en page trouvée au lot 5 (vrai CV en PDF) : titres « Profil professionnel » et
        # « Langues et qualités personnelles », projet sur plusieurs lignes sans puce, lignes « Outils : … »
        # assez longues pour être recollées. Le texte ci-dessous est fictif.
        longue = "Étudiant au DEC en informatique, à l'aise en développement Web, en bases de données et en travail d'équipe"
        cv = f"""Alex Exemple
Québec, QC · alex@exemple.test · (418) 000-0000 · GitHub : github.com/alex-exemple-test
PROFIL PROFESSIONNEL
{longue}
COMPÉTENCES TECHNIQUES
Langages : Java, Python, SQL, JavaScript, PHP, C#, HTML5, CSS3, TypeScript et quelques autres
Outils & Environnements : Git, Docker, Linux, Visual Studio Code, IntelliJ IDEA, Postman
Méthodologies : Agile / Scrum, tests unitaires
PROJETS ACADÉMIQUES
Gestion d'une bibliothèque (Base de
données & Web)
Automne 2026
Technologies : PostgreSQL, PHP
• Schéma relationnel complet.
Site de recettes collaboratif Hiver 2026
Technologies : JavaScript, React, Git
• Interface en React.
EXPÉRIENCE PROFESSIONNELLE
Commis, Épicerie Exemple, 2025
• Service à la clientèle.
LANGUES ET QUALITÉS PERSONNELLES
• Langues : français, anglais.
• Savoir-être : autonomie, rigueur.
"""
        r = self.adapter({"cv": cv}, offer_to_row(OFFRES_AIDE[8], 1))["cv"]  # JavaScript, React, Git, Docker
        texte = r["texte"]
        self.assertTrue(r["ok"], r)
        self.assertEqual(mots(texte), mots(cv))
        self.assertIn("PROFIL PROFESSIONNEL", r["titres"])
        self.assertIn("LANGUES ET QUALITÉS PERSONNELLES", r["titres"])
        # Le projet React passe en premier, avec ses lignes ; l'autre projet garde son titre, sa date et ses détails.
        self.assertLess(texte.index("Site de recettes"), texte.index("Gestion d'une bibliothèque"))
        self.assertIn("Gestion d'une bibliothèque (Base de\ndonnées & Web)\nAutomne 2026\nTechnologies : PostgreSQL, PHP\n• Schéma", texte)
        self.assertIn("\nMéthodologies : Agile / Scrum", texte)  # pas recollée à « Outils : … »
        # Langues et savoir-être restent ensemble, sous leur titre (pas dans l'en-tête).
        self.assertIn("LANGUES ET QUALITÉS PERSONNELLES\n• Langues : français, anglais.\n• Savoir-être", texte)
        self.assertTrue(texte.startswith("Alex Exemple\nQuébec, QC · alex@exemple.test · (418) 000-0000 · GitHub : github.com/alex-exemple-test\n"))

    def test_cv_without_sections_is_not_reorganized(self) -> None:
        row = offer_to_row(OFFRES_AIDE[8], 1)
        r = self.adapter({"cv": CVS["etudiant"]}, row)["cv"]
        self.assertFalse(r["ok"])
        self.assertIn("pas été reconnues", r["raison"])

    # --- Analyse : mêmes conseils que Python ----------------------------------------------
    def test_same_tips_as_python(self) -> None:
        rows = [offer_to_row(item, number) for number, item in enumerate(OFFRES_AIDE, start=1)]
        cvs = {**CVS, "sections": CV_SECTIONS, "bac": "Baccalauréat en informatique. 3 ans d'expérience. Python, React."}
        script = self.ENTETE + """
const sortie = {};
for (const [nom, texte] of Object.entries(d.cvs)) {
  const p = c.profil(texte);
  sortie[nom] = d.offres.map((o) => { const r = c.comparer(p, o); return r ? a.analyser(p, r, o, new Date(d.jour + "T12:00:00")) : null; });
}
console.log(JSON.stringify(sortie));
"""
        javascript = self.run_javascript(script, {"regles": browser_rules(), "cvs": cvs, "offres": rows, "jour": AUJOURDHUI})
        compares = 0
        for nom, texte in cvs.items():
            profile = build_profile(texte)
            for item, resultat in zip(OFFRES_AIDE, javascript[nom]):
                match = match_offer(profile, item)
                with self.subTest(cv=nom, offre=item.title):
                    self.assertEqual(resultat is None, match is None)
                    if match is not None:
                        self.assertEqual(resultat["conseils"], suggestions(profile, match, date.fromisoformat(AUJOURDHUI)))
                        compares += 1
        self.assertGreater(compares, 40)

    def test_strengths_and_gaps(self) -> None:
        row = offer_to_row(OFFRES_AIDE[8], 1)
        script = self.ENTETE + """
const p = c.profil(d.cv);
console.log(JSON.stringify(a.analyser(p, c.comparer(p, d.offre), d.offre)));
"""
        r = self.run_javascript(script, {"regles": browser_rules(), "cv": CV_SECTIONS, "offre": row})
        self.assertIn("Technologies demandées et présentes dans votre CV : JavaScript, React, Git, Docker.", r["forts"])
        self.assertIn("Langue(s) demandée(s) et présente(s) dans votre CV : Français, Anglais.", r["forts"])
        self.assertIn("Expérience demandée : 2 ans.", r["ameliorer"])

    # --- Lettre proposée ------------------------------------------------------------------
    def lettre(self, cv: str, item_index: int, anglais: bool = False) -> str:
        row = offer_to_row(OFFRES_AIDE[item_index], 1)
        script = self.ENTETE + """
const p = c.profil(d.cv);
console.log(JSON.stringify(a.lettre(d.cv, p, c.comparer(p, d.offre), d.offre, { anglais: d.anglais, aujourdhui: new Date(2026, 11, 9) })));
"""
        return self.run_javascript(script, {"regles": browser_rules(), "cv": cv, "offre": row, "anglais": anglais})

    def test_letter_uses_the_offer_and_quotes_the_cv(self) -> None:
        texte = self.lettre(CV_SECTIONS, 8)
        self.assertIn("poste de Développeur Web junior chez Studio Exemple, à Québec", texte)
        self.assertIn("Votre offre demande notamment JavaScript, React, Git et Docker.", texte)
        # La phrase du CV est citée telle quelle.
        self.assertIn("« Site de recettes en React et Node.js, avec une API REST. »", texte)
        self.assertIn("« Développer des interfaces »", texte)
        self.assertIn("Je parle français et anglais.", texte)
        self.assertNotIn("Je cherche un stage", texte)
        self.assertIn("le 9 décembre 2026", texte)
        # Ce que la page ne peut pas savoir reste à compléter, et le vérificateur de lettre le signale.
        check = check_letter(texte, OFFRES_AIDE[8])
        self.assertIn("[pourquoi cet employeur vous intéresse]", check.placeholders)
        self.assertIn("[Votre prénom et nom]", check.placeholders)
        self.assertTrue(check.employer_mentioned)
        self.assertTrue(check.title_mentioned)
        self.assertEqual(check.technologies_missing, [])

    def test_letter_in_english(self) -> None:
        texte = self.lettre(CV_SECTIONS, 8, anglais=True)
        self.assertIn("Dear Hiring Manager,", texte)
        self.assertIn("I speak French and English.", texte)
        self.assertIn("[why this company interests me]", texte)
        self.assertNotIn("Madame", texte)

    def test_letter_without_matching_project_invents_nothing(self) -> None:
        texte = self.lettre(CVS["vide"], 8)
        self.assertNotIn("Mon CV en donne", texte)
        self.assertNotIn("Votre offre demande notamment", texte)
        self.assertIn("[pourquoi cet employeur vous intéresse]", texte)

    # --- Fichier Word ---------------------------------------------------------------------
    def test_word_file_reads_back_in_python(self) -> None:
        # \x0c (saut de page) vient parfois d'un PDF : interdit en XML, il est retiré.
        texte = "Camille Exemple\n\nCompétences\nC# & SQL <avancé> « oui »\x0c\nLigne 2"
        script = self.ENTETE + """
const octets = fichierDocx(d.texte, ["Compétences"]);
require("fs").writeFileSync(require("path").join(process.argv[5], "essai.docx"), octets);
console.log(JSON.stringify(Array.from(octets)));
"""
        octets = bytes(self.run_javascript(script, {"regles": browser_rules(), "texte": texte}))
        with TemporaryDirectory() as folder:
            fichier = Path(folder) / "essai.docx"
            fichier.write_bytes(octets)
            with zipfile.ZipFile(fichier) as archive:
                self.assertIsNone(archive.testzip())  # sommes de contrôle correctes
                document = archive.read("word/document.xml").decode("utf-8")
            self.assertEqual(_read_docx(fichier), texte.replace("\x0c", ""))
        self.assertIn("<w:b/></w:rPr><w:t xml:space=\"preserve\">Compétences<", document)
        self.assertEqual(document.count("<w:b/>"), 1)


class AideDansLaPageTests(unittest.TestCase):
    def test_page_has_the_script_and_the_buttons(self) -> None:
        page = build_html(OFFERS, generated_on="2026-12-09")
        self.assertIn("function creerAideCandidature", page)
        for ident in ("aide-forts", "cv-adapte", "cv-adapte-docx", "lettre-proposee", "lettre-proposee-verifier"):
            self.assertIn(f'id="{ident}"', page)
        self.assertNotIn("innerHTML", CANDIDATURE_SCRIPT_FILE.read_text(encoding="utf-8"))
        # Rien n'est envoyé : aucune requête réseau dans le script de l'aide.
        self.assertNotIn("fetch(", CANDIDATURE_SCRIPT_FILE.read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("node"), "Node.js n'est pas installé")
    def test_scripts_of_the_page_are_valid_javascript(self) -> None:
        # Dans la page, « </ » devient « <\\/ » (sinon la balise <script> se fermerait).
        # Une expression comme /</g devenait alors /<\\/g et bloquait toute la page.
        page = build_html(OFFERS, generated_on="2026-12-09")
        scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
        self.assertTrue(scripts)
        with TemporaryDirectory() as folder:
            for numero, script in enumerate(scripts):
                fichier = Path(folder) / f"script{numero}.js"
                fichier.write_text(script, encoding="utf-8")
                result = subprocess.run(["node", "--check", str(fichier)], capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(result.returncode, 0, result.stderr[:500])


if __name__ == "__main__":
    unittest.main()
