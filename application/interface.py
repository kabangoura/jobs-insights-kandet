"""Page HTML pour chercher les offres dans un navigateur (sans serveur, sans Internet).

La page est un seul fichier : les offres sont incluses en JSON, et un petit
programme JavaScript fait la recherche, les filtres, le tri et l'export CSV.
"""

from __future__ import annotations

from datetime import date, datetime
import html
import json
from pathlib import Path

from modele import AggregatedOffer
from normalisation import annual_equivalent, work_mode_of
from score_dec import dec_score, load_program
from semblables import republished, similar_groups
from texte import announcement_language, french_date


STAGE_LABELS = {"confirmed_stage": "Stage", "possible_stage": "Stage possible"}
# Types d'emploi de Remotive, écrits en anglais dans l'API.
JOB_TYPE_LABELS = {
    "full_time": "Temps plein",
    "part_time": "Temps partiel",
    "contract": "Contrat",
    "freelance": "Travail autonome",
    "internship": "Stage",
    "other": "",
}
TEMPLATE_FILE = Path(__file__).with_name("interface_modele.html")
CV_SCRIPT_FILE = Path(__file__).with_name("interface_cv.js")
STATS_SCRIPT_FILE = Path(__file__).with_name("interface_stats.js")
SUIVI_SCRIPT_FILE = Path(__file__).with_name("interface_suivi.js")
CANDIDATURE_SCRIPT_FILE = Path(__file__).with_name("interface_candidature.js")


def browser_rules() -> dict[str, object]:
    """Les expressions de competences.py et candidature.py, copiées telles quelles dans la page.

    Ainsi la comparaison avec un CV et la vérification d'une lettre dans le navigateur
    utilisent exactement les mêmes règles que `main.py --cv` et `main.py --lettre`
    (vérifié par test_interface_cv.py).
    """
    import lettre
    from candidature import LANGUAGE_WORDS, STAGE_WANTED_PATTERN, STUDENT_PATTERN
    from competences import DESCRIPTION_EXPERIENCE, SKILL_PATTERNS, TECHNOLOGY_PATTERNS

    return {
        "technologies": TECHNOLOGY_PATTERNS,
        "competences": SKILL_PATTERNS,
        "experienceDescription": DESCRIPTION_EXPERIENCE.pattern,
        "etudiant": STUDENT_PATTERN.pattern,
        "stageRecherche": STAGE_WANTED_PATTERN.pattern,
        "langues": LANGUAGE_WORDS,
        "lettre": {
            "motsVides": sorted(lettre.STOP_WORDS),
            "motsEmployeur": sorted(lettre.EMPLOYER_COMMON),
            "zonesARemplir": lettre.PLACEHOLDER_PATTERN.pattern,
            "longueurRacine": lettre.STEM_LENGTH,
            "maxMotsCles": lettre.MAX_KEYWORDS,
            "motsMin": lettre.MIN_WORDS,
            "motsMax": lettre.MAX_WORDS,
        },
    }


def offer_to_row(offer: AggregatedOffer, number: int) -> dict[str, object]:
    """Garde seulement ce que la page affiche ou filtre."""
    first = offer.source_records[0] if offer.source_records else None
    return {
        "id": number,
        "titre": offer.original_title or offer.title,
        "titreCnp": offer.title if offer.original_title and offer.original_title != offer.title else "",
        "titreTri": offer.title,  # même ordre qu'en Python quand deux notes sont égales
        # Pour la vérification d'une lettre (mêmes données que lettre.py)
        "titreEmployeur": offer.original_title,
        "taches": offer.tasks,
        "aDescription": bool(offer.description.strip()),
        "nouvelle": offer.new_since_previous,
        "employeur": offer.employer,
        "ville": offer.city,
        "region": offer.region,
        "lieu": offer.location,
        "salMin": offer.salary_min,
        "salMax": offer.salary_max,
        "unite": offer.salary_unit,
        "devise": offer.salary_currency,
        "negocier": offer.salary_negotiable,
        "equiv": _equivalent(offer),
        # Annonceur de masse (fiches.mass_posters) : nombre d'annonces de cet employeur, sinon 0.
        "masse": max((int(r.source_data.get("mass_poster") or 0) for r in offer.source_records), default=0),
        "niveau": offer.level,
        "experience": offer.experience,
        "experienceMin": offer.experience_years_min,
        "technos": offer.technologies,
        "competences": offer.skills,
        "stage": STAGE_LABELS.get(offer.stage_status, ""),
        "type": JOB_TYPE_LABELS.get(offer.job_type, offer.job_type),
        # Aussi pour un offres.json plus ancien : « À distance » devient « Télétravail », etc.
        "mode": work_mode_of(offer.work_mode, offer.location, offer.original_title or offer.title),
        "publiee": offer.published_at,
        "expire": offer.expires_at,
        "resume": offer.summary,
        # Texte complet pour la fiche détaillée : un paragraphe par ligne, « • » pour une liste.
        # La page reste sur cet ordinateur (offres.html n'est pas publié) : rien n'est republié.
        "description": offer.description,
        "etudes": offer.education,
        "langues": offer.languages,  # langues demandées pour le poste
        "langue": announcement_language(f"{offer.original_title or offer.title} {offer.description}"),  # langue de l'annonce
        "sites": [record.origin_site or record.source for record in offer.source_records],
        "lien": first.url if first else "",
        "source": first.source if first else "",
        "lienOrigine": offer.original_url,
    }


def _equivalent(offer: AggregatedOffer) -> dict[str, object] | None:
    """Salaire annuel équivalent (normalisation.annual_equivalent) : heures de la fiche du Guichet-Emplois."""
    hours = next((str((r.source_data.get("posting") or {}).get("work_hours") or "")
                  for r in offer.source_records if (r.source_data.get("posting") or {}).get("work_hours")), "")
    found = annual_equivalent(offer.salary_min, offer.salary_max, offer.salary_unit, hours)
    return None if found is None else {"min": found[0], "max": found[1], "calcul": found[2]}


def _json_for_html(rows: object) -> str:
    """JSON sûr à placer dans une balise <script> (« </ » ne peut pas fermer la balise)."""
    return json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")


def page_created_text(moment: datetime | None = None) -> str:
    """« page créée le 24 novembre 2026 à 17 h 40 » : on voit tout de suite si la page est à jour."""
    moment = moment or datetime.now()
    return f"page créée le {french_date(moment.date().isoformat())} à {moment.hour} h {moment.minute:02d}"


def count_text(posts: int, announcements: int) -> str:
    """« 171 offres (183 annonces) » quand des annonces semblables sont regroupées."""
    text = f"{posts} offre{'s' if posts > 1 else ''}"
    return text if posts == announcements else f"{text} ({announcements} annonces)"


def _script(path: Path) -> str:
    """Script JavaScript à placer dans la page (« </ » ne peut pas fermer la balise <script>)."""
    return path.read_text(encoding="utf-8").replace("</", "<\\/")


def build_html(offers: list[AggregatedOffer], generated_on: str | None = None, changes_text: str = "",
               history: list[dict[str, object]] | None = None, trend: dict[str, object] | None = None) -> str:
    """Page complète, pour l'onglet Statistiques :
    - `history` : une ligne par jour de collecte (historique.read_history) ;
    - `trend` : tendance mensuelle des données ouvertes (open_data_for_page), ou None.
    """
    rows = [offer_to_row(offer, number) for number, offer in enumerate(offers, start=1)]
    # Annonces semblables (semblables.py) : la page les montre sur une seule carte.
    groups = similar_groups(offers)
    for row, group, again in zip(rows, groups, republished(offers, groups)):
        row["groupe"] = group + 1  # numéro (id) de la première annonce du groupe
        row["republiee"] = again
    # Score « étudiant du DEC » (score_dec.py), calculé ici une seule fois pour toute la page.
    program = load_program()
    for row, offer in zip(rows, offers):
        score = dec_score(offer, program["technologies"])
        row["scoreDec"] = score.total
        row["scoreDecDetail"] = score.parts
    generated_on = generated_on or date.today().isoformat()
    template = TEMPLATE_FILE.read_text(encoding="utf-8")
    return (
        template.replace("{{DATE}}", html.escape(french_date(generated_on)))
        .replace("{{CREATION}}", html.escape(page_created_text()))
        .replace("{{NOUVEAUTES}}", html.escape(changes_text))
        .replace("{{NOMBRE}}", count_text(len(set(groups)), len(rows)))
        .replace("{{REGLES}}", _json_for_html(browser_rules()))
        .replace("{{SCRIPT_CV}}", _script(CV_SCRIPT_FILE))
        .replace("{{SCRIPT_STATS}}", _script(STATS_SCRIPT_FILE))
        .replace("{{SCRIPT_SUIVI}}", _script(SUIVI_SCRIPT_FILE))
        .replace("{{SCRIPT_CANDIDATURE}}", _script(CANDIDATURE_SCRIPT_FILE))
        .replace("{{HISTORIQUE}}", _json_for_html(history or []))
        .replace("{{TENDANCE}}", _json_for_html(trend or {}))
        .replace("{{DONNEES}}", _json_for_html(rows))
    )


def write_html(offers: list[AggregatedOffer], path: Path, generated_on: str | None = None, changes_text: str = "",
               history: list[dict[str, object]] | None = None, trend: dict[str, object] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_html(offers, generated_on, changes_text, history, trend), encoding="utf-8")


def open_data_for_page(document: dict[str, object]) -> dict[str, object] | None:
    """Les mois des données ouvertes et la mention de la source à afficher (Licence du gouvernement ouvert)."""
    from donnees_ouvertes import trend_for_page
    months = trend_for_page(document)
    if not months:
        return None
    return {key: document.get(key, "") for key in ("source", "page", "licence", "licence_url", "attribution", "filtre")} | {"mois": months}
