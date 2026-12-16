"""Assistant de recherche d'emploi et de stage en informatique (projet final).

Point d'entrée en ligne de commande. Le travail est réparti dans les modules :
collecte (HTTP), guichet, fiches, remotive, autres_sources (Jobicy, Greenhouse, Lever), normalisation, fusion (doublons),
competences, analyse (statistiques), regions, filtres, export (CSV), interface (page HTML)
candidature (comparaison avec un CV) et lettre (vérification d'une lettre de motivation).

Lancer depuis la racine du dépôt :
    python .\\application\\main.py
Aide sur toutes les options :
    python .\\application\\main.py --help
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import time

from analyse import build_summary
from candidature import build_profile, build_report, rank_offers, read_cv, stage_offers, suggestions
from competences import enrich_offer
from export import load_offers, write_csv
from fiches import enrich_with_postings
from filtres import Filters, filter_offers
from fusion import aggregate_records
from interface import open_data_for_page, write_html
from lettre import build_letter_report, check_letter, find_offer, letter_tips
from texte import french_date
from guichet import CNP_CODES_TI, GUICHET_DELAY_SECONDS, GUICHET_SEARCH_URL, fetch_guichet
from autres_sources import GREENHOUSE_URL, JOBICY_URL, LEVER_URL, collect_other_sources
from donnees_ouvertes import DEFAULT_MONTHS, load_summary as load_open_data, update as update_open_data
from historique import Changes, append_history, clean_cache, compare_with_previous, load_previous, read_history
from nouveautes import build_summary as build_news_summary
from score_dec import dec_score, load_program
from semblables import republished, similar_groups
from modele import AggregatedOffer, SourceRecord
from normalisation import normalize_record
from remotive import (
    REMOTIVE_API_URL,
    REMOTIVE_MAX_REQUESTS_PER_DAY,
    load_remotive_payload,
    parse_remotive_payload,
)


DOSSIER = Path(__file__).resolve().parent


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Collecte d'offres TI : Guichet-Emplois (recherche HTML et fiches), Remotive, Jobicy, "
                    "Greenhouse et Lever (API publiques)."
    )
    collecte = parser.add_argument_group("collecte")
    collecte.add_argument(
        "--terme",
        action="append",
        default=[],
        help="Mot-clé Guichet-Emplois (répétable). Par défaut : aucun, seuls les codes CNP TI filtrent.",
    )
    collecte.add_argument("--province", default="QC", help="Province Guichet-Emplois (défaut : QC).")
    collecte.add_argument(
        "--toutes-provinces",
        action="store_true",
        help="Ne pas filtrer le Guichet-Emplois par province.",
    )
    collecte.add_argument(
        "--tous-domaines",
        action="store_true",
        help="Ne pas filtrer par codes CNP (à combiner avec --terme).",
    )
    collecte.add_argument(
        "--remotive-canada",
        action="store_true",
        help="Garder seulement les offres Remotive ouvertes au Canada, à l'Amérique du Nord ou au monde entier.",
    )
    collecte.add_argument(
        "--rafraichir-remotive",
        action="store_true",
        help="Ignorer le cache Remotive (l'API demande au plus 4 appels par jour).",
    )
    collecte.add_argument("--sans-remotive", action="store_true", help="Ne pas interroger Remotive.")
    collecte.add_argument("--sans-autres-sources", action="store_true",
                          help="Ne pas interroger Jobicy ni les pages carrières d'employeurs (pages_carrieres.json).")
    collecte.add_argument(
        "--sans-fiches",
        action="store_true",
        help="Ne pas lire les fiches des offres (collecte rapide, comme au livrable 2).",
    )
    collecte.add_argument(
        "--max-fiches",
        type=int,
        help="Lire seulement les N premières fiches (pour un essai court). Par défaut : toutes.",
    )
    collecte.add_argument(
        "--cache-fiches",
        type=Path,
        default=DOSSIER / "cache" / "fiches",
        help="Dossier où les fiches téléchargées sont gardées (défaut : cache/fiches).",
    )
    collecte.add_argument(
        "--depuis",
        type=Path,
        help="Ne rien télécharger : relire un offres.json déjà produit (pour filtrer ou exporter vite).",
    )

    filtres = parser.add_argument_group("filtres (affichage et CSV ; offres.json garde toutes les offres)")
    filtres.add_argument("--ville", default="", help="Ex. --ville Montréal (accents facultatifs).")
    filtres.add_argument(
        "--region",
        default="",
        help="Région administrative ou début de son nom : --region Montérégie, --region capitale.",
    )
    filtres.add_argument("--techno", default="", help="Ex. --techno Python, --techno SQL, --techno \"C#\".")
    filtres.add_argument("--niveau", default="", help="débutant, intermédiaire ou avancé.")
    filtres.add_argument("--stages", action="store_true", help="Seulement les stages (confirmés ou possibles).")
    filtres.add_argument(
        "--salaire-min",
        type=float,
        help="Bas de la fourchette au moins égal à ce montant (ex. 60000), dans l'unité --unite-salaire.",
    )
    filtres.add_argument(
        "--unite-salaire",
        default="année",
        help="Unité pour --salaire-min : heure, jour, semaine, mois ou année (défaut : année).",
    )
    filtres.add_argument("--employeur", default="", help="Partie du nom de l'employeur.")

    cv = parser.add_argument_group("aide à la candidature (le CV reste sur l'ordinateur)")
    cv.add_argument("--cv", type=Path, help="CV en .pdf, .docx ou .txt : classe les offres affichées selon ce CV.")
    cv.add_argument("--nb-offres", type=int, default=10, help="Nombre d'offres à montrer avec --cv ou --score-dec (défaut : 10).")
    cv.add_argument("--nouveautes", action="store_true",
                    help="Résumé des nouvelles offres depuis la collecte précédente : nouveaux stages, offres proches "
                         "du CV (avec --cv), puis les autres par score DEC. Enregistré dans rapport-nouveautes.md.")
    cv.add_argument("--score-dec", action="store_true",
                    help="Classer les offres affichées selon le score « étudiant du DEC » (stage, niveau, technologies vues au DEC).")
    cv.add_argument(
        "--rapport-cv",
        type=Path,
        nargs="?",
        const=DOSSIER / "rapport-candidature.md",
        help="Écrire le classement et les suggestions dans un fichier (défaut : rapport-candidature.md).",
    )

    cv.add_argument("--lettre", type=Path, help="Lettre de motivation (.pdf, .docx ou .txt) à vérifier pour l'offre --offre.")
    cv.add_argument(
        "--offre",
        default="",
        help="Offre visée par la lettre : numéro du Guichet-Emplois (ex. 50585958) ou lien de l'offre.",
    )
    cv.add_argument(
        "--rapport-lettre",
        type=Path,
        nargs="?",
        const=DOSSIER / "rapport-lettre.md",
        help="Écrire la vérification de la lettre dans un fichier (défaut : rapport-lettre.md).",
    )

    sorties = parser.add_argument_group("sorties")
    sorties.add_argument(
        "--sortie",
        type=Path,
        default=DOSSIER / "offres.json",
        help="Fichier JSON de sortie (défaut : offres.json à côté du script).",
    )
    sorties.add_argument(
        "--csv",
        type=Path,
        nargs="?",
        const=DOSSIER / "offres.csv",
        help="Exporter les offres affichées en CSV pour Excel (défaut : offres.csv à côté du script).",
    )
    sorties.add_argument(
        "--html",
        type=Path,
        nargs="?",
        const=True,
        help="Page avec seulement les offres filtrées (défaut : offres.html, à côté de offres.json). "
             "Sans cette option, offres.html est quand même recréée à chaque lancement, avec toutes les offres.",
    )
    sorties.add_argument(
        "--sans-html",
        action="store_true",
        help="Ne pas recréer offres.html.",
    )
    sorties.add_argument(
        "--donnees-ouvertes",
        type=int,
        nargs="?",
        const=DEFAULT_MONTHS,
        metavar="MOIS",
        help="Lire les données ouvertes du Guichet-Emplois (un fichier d'environ 60 Mo par mois, lu en continu) "
             f"pour la tendance des {DEFAULT_MONTHS} derniers mois dans l'onglet Statistiques. Les mois déjà lus sont gardés.",
    )
    sorties.add_argument(
        "--echantillon",
        type=Path,
        help="Écrit aussi un petit fichier d'offres récentes de toutes les sources (sans les annonceurs de masse), "
             "à relire avec --depuis.",
    )
    sorties.add_argument(
        "--sans-sauvegarde",
        action="store_true",
        help="Ne pas écrire offres.json (ni recréer offres.html, sauf avec --html).",
    )
    sorties.add_argument(
        "--nettoyer-cache",
        action="store_true",
        help="Après une collecte complète, retirer du cache les fiches des offres qui ne sont plus en ligne.",
    )
    sorties.add_argument(
        "--resume-seulement",
        action="store_true",
        help="Afficher les statistiques sans la liste des offres.",
    )
    return parser


def print_offer(offer: AggregatedOffer) -> None:
    sites = ", ".join(record.origin_site or record.source for record in offer.source_records)
    salary = ""
    if offer.salary_min is not None:
        top = f" à {offer.salary_max:g}" if offer.salary_max is not None else ""
        salary = f" | {offer.salary_min:g}{top} $ / {offer.salary_unit or '?'}"
    print(
        f"- {offer.published_at or '????-??-??'} | {offer.original_title or offer.title} | "
        f"{offer.employer or 'Employeur non précisé'} | {offer.city or offer.location or 'Lieu non précisé'}"
        f"{salary} | {sites}"
    )


def print_summary(summary: dict[str, object]) -> None:
    print(f"Sites d'origine (Guichet-Emplois) : {summary['guichet_by_origin_site']}")
    print(f"Champs remplis : {summary['filled_fields']}")
    print(f"Offres publiées sur plusieurs sites (fusionnées) : {summary['merged_offers']}")
    without = summary["without_description_by_site"]
    if without:
        print(f"Sans description (détail seulement sur le site d'origine) : {sum(without.values())} {without}")
    print(f"Stages : {summary['stage_classification']}")
    print(f"Niveaux : {summary['levels']}")
    print(f"Top technologies : {summary['top_technologies']}")
    print(f"Top compétences : {summary['top_skills']}")
    print(f"Top villes : {summary['top_cities']}")
    print(f"Régions : {summary['regions']}")
    print("Salaires (valeur basse médiane, plus bas, plus haut) :")
    for key, stats in summary["salaries"].items():  # type: ignore[union-attr]
        print(
            f"  {key} : {stats['offers']} offres, médiane {stats['median_low']}, "
            f"de {stats['lowest']} à {stats['highest']}"
        )
    print(f"Offres qui expirent dans 7 jours : {len(summary['expiring_within_7_days'])}")  # type: ignore[arg-type]


def readable_error(text: str) -> str:
    """Erreur de réseau en mots simples : « <urlopen error [WinError 10061] …> » ne dit rien à l'utilisateur."""
    if re.search(r"urlopen error|getaddrinfo|timed out|Connection (refused|reset|aborted)|RemoteDisconnected", text):
        cause = "délai dépassé" if "timed out" in text else "connexion impossible"
        source = text.split(" : ", 1)[0] if " : " in text else ""
        return (f"{source} : " if source else "") + f"{cause} (Internet coupé, ou site en panne). Les autres sources continuent."
    return text


def collect(args: argparse.Namespace) -> tuple[list[AggregatedOffer], dict[str, object]]:
    """Collecte en ligne : pages de résultats, fiches, Remotive, puis enrichissement."""
    province = None if args.toutes_provinces else args.province
    cnp_codes = None if args.tous_domaines else tuple(CNP_CODES_TI)
    terms = args.terme or [""]
    source_records: list[SourceRecord] = []
    searches: list[dict[str, object]] = []
    errors: list[str] = []

    for index, term in enumerate(terms):
        if index > 0:
            time.sleep(GUICHET_DELAY_SECONDS)
        label = f"« {term} »" if term else "codes CNP TI"
        try:
            records, search = fetch_guichet(
                term,
                province,
                cnp_codes,
                progress=lambda page, count, total: print(
                    f"Guichet-Emplois ({label}) page {page} : {count} offres"
                    + (f" / {total} annoncées" if total is not None else ""),
                    file=sys.stderr,
                ),
            )
            source_records.extend(records)
            searches.append(search)
            if search.get("error"):
                # Les pages déjà lues sont gardées ; la collecte n'est pas complète (pas de ménage du cache).
                errors.append(f"Guichet-Emplois ({label}) arrêté après {search['pages_read']} page(s), "
                              f"{search['collected']} annonces gardées : {search['error']}")
        except (OSError, ValueError) as error:
            errors.append(f"Guichet-Emplois ({label}) : {error}")

    postings: dict[str, object] | None = None
    if not args.sans_fiches and source_records:
        postings = enrich_with_postings(
            source_records,
            args.cache_fiches,
            max_postings=args.max_fiches,
            progress=lambda index, total, cached: print(
                f"Fiche {index}/{total}" + (" (cache)" if cached else ""),
                file=sys.stderr,
            ),
        )

    remotive_total: object = None
    if not args.sans_remotive:
        try:
            payload = load_remotive_payload(DOSSIER / "remotive-cache.json", refresh=args.rafraichir_remotive)
            remotive_total = payload.get("total-job-count", len(payload.get("jobs") or []))
            source_records.extend(parse_remotive_payload(payload, location_filter=args.remotive_canada))
        except (OSError, ValueError) as error:
            errors.append(f"Remotive : {error}")

    other_counts: dict[str, int] = {}
    if not args.sans_autres_sources:
        # Jobicy et pages carrières (Greenhouse, Lever) : autres_sources.py, cache d'une heure.
        records, other_errors, other_counts = collect_other_sources(
            args.cache_fiches.parent / "autres-sources", log=lambda text: print(text, file=sys.stderr))
        source_records.extend(records)
        errors.extend(other_errors)

    errors = [readable_error(error) for error in errors]
    for error in errors:
        print(f"AVERTISSEMENT : {error}", file=sys.stderr)
    if not source_records and errors:
        raise SystemExit("Aucune offre récupérée (voir les avertissements ci-dessus). "
                         "Rien n'a été modifié : les offres de la dernière collecte sont gardées. "
                         "Vérifiez la connexion à Internet, puis relancez la mise à jour.")

    for record in source_records:
        normalize_record(record)
    offers = aggregate_records(source_records)
    for offer in offers:
        enrich_offer(offer)

    print(f"\n{len(offers)} offres uniques ({len(source_records)} annonces lues).")
    for search in searches:
        print(
            f"Guichet-Emplois {search['term'] or '(codes CNP TI)'} : {search['collected']} récupérées"
            f" / {search['announced_total']} annoncées, {search['pages_read']} page(s)"
        )
    if remotive_total is not None:
        kept = sum(offer.source_records[0].source == "Remotive" for offer in offers)
        print(f"Remotive : {kept} gardées sur {remotive_total} dans l'API")
    if other_counts:
        print(f"Autres sources : {sum(other_counts.values())} offres TI lues "
              f"({', '.join(f'{name} {count}' for name, count in other_counts.items() if count)})")
    if postings is not None:
        print(
            f"Fiches lues : {postings['read']} ({postings['from_cache']} du cache, "
            f"{postings['downloaded']} téléchargées, dont {postings.get('refreshed', 0)} relues car leur date limite "
            f"était passée dans le cache), erreurs : {len(postings['errors'])}"  # type: ignore[arg-type]
        )
        if postings.get("mass_posters"):
            # Annonceurs de masse : fiches lues peu à peu (fiches.MASS_POSTER_NEW_POSTINGS par collecte).
            names = ", ".join(f"{name} ({count} annonces)" for name, count in postings["mass_posters"].items())  # type: ignore[union-attr]
            print(f"Annonceurs de masse : {names} ; {postings['skipped_mass_poster']} fiche(s) laissée(s) pour les prochaines collectes")

    report = {
        "parameters": {
            "province": province,
            "cnp_codes": list(cnp_codes or []),
            "terms": [term for term in terms if term],
            "remotive_canada_only": args.remotive_canada,
        },
        "errors": errors,
        "guichet_searches": searches,
        "postings": postings,
        "remotive_total_in_api": remotive_total,
    }
    return offers, report


def save_json(args: argparse.Namespace, offers: list[AggregatedOffer], report: dict[str, object], summary: dict[str, object]) -> None:
    generated_at = datetime.now(timezone.utc).isoformat()
    document = {
        "generated_at": generated_at,
        "parameters": report["parameters"],
        "sources": {
            "Guichet-Emplois": GUICHET_SEARCH_URL, "Remotive": REMOTIVE_API_URL, "Jobicy": JOBICY_URL,
            "Greenhouse": GREENHOUSE_URL, "Lever": LEVER_URL,
        },
        "remotive_notice": (
            "Offres Remotive : garder l'attribution et le lien d'origine, ne pas les republier "
            f"sur un site tiers, au plus {REMOTIVE_MAX_REQUESTS_PER_DAY} appels par jour."
        ),
        "errors": report["errors"],
        "guichet_searches": report["guichet_searches"],
        "postings": report["postings"],
        "changes_since_previous": report["changes"].as_dict() if report.get("changes") else None,
        "remotive_total_in_api": report["remotive_total_in_api"],
        "offer_count": len(offers),
        "summary": summary,
        "offers": [asdict(offer) for offer in offers],
    }
    args.sortie.parent.mkdir(parents=True, exist_ok=True)
    args.sortie.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Résultats enregistrés dans : {args.sortie}")

    if args.echantillon:
        sample = [asdict(offer) for offer in sample_offers(offers)]
        args.echantillon.write_text(
            json.dumps({"generated_at": generated_at, "offers": sample}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Échantillon enregistré dans : {args.echantillon}")


def sample_offers(offers: list[AggregatedOffer], per_source: int = 10) -> list[AggregatedOffer]:
    """Les offres les plus récentes de chaque source, sans les annonceurs de masse (fichier --echantillon)."""
    by_source: dict[str, list[AggregatedOffer]] = {}
    for offer in sorted(offers, key=lambda item: item.published_at or "", reverse=True):
        if any(record.source_data.get("mass_poster") for record in offer.source_records):
            continue
        by_source.setdefault(offer.source_records[0].source, []).append(offer)
    return [offer for group in by_source.values() for offer in group[:per_source]]


def compare_cv(args: argparse.Namespace, offers: list[AggregatedOffer], filters: Filters) -> None:
    """Classe les offres selon le CV et affiche des suggestions pour les 3 premières."""
    try:
        profile = build_profile(read_cv(args.cv))
    except (OSError, ValueError) as error:
        raise SystemExit(f"Impossible de lire le CV {args.cv} : {error}")

    matches, without_information = rank_offers(profile, offers)
    print(f"\n=== Comparaison avec le CV {args.cv.name} ===")
    print(f"Technologies trouvées dans le CV : {', '.join(profile.technologies) or 'aucune'}")
    print(f"Compétences : {', '.join(profile.skills) or 'aucune'}")
    years = "non précisée" if profile.years is None else f"{profile.years:g} an(s), niveau {profile.level}"
    print(f"Expérience : {years} | Langues : {', '.join(profile.languages) or 'non précisées'}"
          f" | Cherche un stage : {'oui' if profile.wants_stage else 'non'}")
    print(f"{len(matches)} offres comparées, {without_information} sans technologie ni compétence listée.\n")
    for rank, match in enumerate(matches[: args.nb_offres], start=1):
        offer = match.offer
        print(
            f"{rank:2d}. [{match.score:3d}/100] {offer.original_title or offer.title} | "
            f"{offer.employer or 'Employeur non précisé'} | {offer.city or offer.location or 'Lieu non précisé'}"
        )
        print(f"      en commun : {', '.join(match.shared_technologies + match.shared_skills) or 'rien'}"
              f" | manque : {', '.join(match.missing_technologies) or 'rien'}")
    if profile.wants_stage:
        stages = stage_offers(matches)
        print("\nStages dans le classement : " + (
            "; ".join(f"n° {rank} {m.offer.original_title or m.offer.title} ({m.offer.employer})" for rank, m in stages)
            or "aucun parmi ces offres"))
    for rank, match in enumerate(matches[:3], start=1):
        print(f"\nSuggestions pour l'offre n° {rank} ({match.offer.original_title or match.offer.title}) :")
        for tip in suggestions(profile, match):
            print(f"  - {tip}")
    if args.rapport_cv:
        report = build_report(profile, matches, without_information, filters.describe(), top=args.nb_offres)
        args.rapport_cv.parent.mkdir(parents=True, exist_ok=True)
        args.rapport_cv.write_text(report, encoding="utf-8")
        print(f"\nRapport enregistré dans : {args.rapport_cv}")


def verify_letter(args: argparse.Namespace, offers: list[AggregatedOffer]) -> None:
    """Vérifie une lettre de motivation pour l'offre choisie avec --offre."""
    if not args.offre:
        raise SystemExit("Indiquez l'offre visée avec --offre (numéro du Guichet-Emplois ou lien de l'offre).")
    offer = find_offer(offers, args.offre)
    if offer is None:
        raise SystemExit(f"Offre « {args.offre} » introuvable dans les offres collectées. "
                         "Copiez son lien depuis offres.html ou depuis le Guichet-Emplois.")
    try:
        letter = read_cv(args.lettre)
        cv_technologies = build_profile(read_cv(args.cv)).technologies if args.cv else None
    except (OSError, ValueError) as error:
        raise SystemExit(f"Impossible de lire le fichier : {error}")

    check = check_letter(letter, offer)
    tips = letter_tips(check, offer, cv_technologies)
    print(f"\n=== Lettre {args.lettre.name} pour « {offer.original_title or offer.title} » ({offer.employer}) ===")
    print(f"{check.word_count} mots | employeur cité : {'oui' if check.employer_mentioned else 'non'}"
          f" | poste cité : {'oui' if check.title_mentioned else 'non'}")
    print(f"Technologies de l'offre citées : {', '.join(check.technologies_cited) or 'aucune'}"
          f" | absentes : {', '.join(check.technologies_missing) or 'aucune'}")
    for tip in tips:
        print(f"  - {tip}")
    if args.rapport_lettre:
        args.rapport_lettre.parent.mkdir(parents=True, exist_ok=True)
        args.rapport_lettre.write_text(build_letter_report(check, offer, tips), encoding="utf-8")
        print(f"Rapport enregistré dans : {args.rapport_lettre}")


def collected_on(path: Path) -> str | None:
    """Date de la collecte écrite dans un offres.json (AAAA-MM-JJ), si elle y est."""
    try:
        value = json.loads(path.read_text(encoding="utf-8")).get("generated_at", "")
        return datetime.fromisoformat(value).astimezone().date().isoformat()
    except (OSError, ValueError, AttributeError, TypeError):
        return None


def describe_changes(offers: list[AggregatedOffer], previous_date: str) -> str:
    """Phrase affichée en haut de la page HTML.

    On compte comme dans la page : les annonces semblables font une seule offre
    (semblables.py), une annonce republiée n'est pas une nouvelle offre, et les annonceurs
    de masse (fiches.mass_posters), masqués par défaut dans la page, ne sont pas comptés.
    """
    offers = [offer for offer in offers
              if not any(record.source_data.get("mass_poster") for record in offer.source_records)]
    groups = similar_groups(offers)
    again = republished(offers, groups)
    new_offers = len({groups[i] for i, offer in enumerate(offers) if offer.new_since_previous and not again[i]})
    plural = "s" if new_offers > 1 else ""
    text = f" · {new_offers} nouvelle{plural} offre{plural} depuis la collecte du {french_date(previous_date)}"
    if any(again):
        count = sum(again)
        text += f" (et {count} annonce{'s' if count > 1 else ''} republiée{'s' if count > 1 else ''})"
    return text


def print_changes(changes: Changes, had_errors: bool) -> None:
    print(
        f"\nDepuis la collecte du {french_date(changes.previous_date)} : {changes.new_count} nouvelle(s) offre(s), "
        f"{len(changes.gone)} disparue(s) (dont {changes.gone_before_expiry} retirée(s) avant leur date limite), "
        f"{changes.kept_count} toujours en ligne."
    )
    if had_errors:
        print("ATTENTION : la collecte a eu des erreurs. Certaines offres « disparues » sont peut-être encore en ligne.")


def print_dec_ranking(offers: list[AggregatedOffer], count: int) -> None:
    """Les offres les plus adaptées à un étudiant du DEC, avec l'explication de chaque score."""
    program = load_program()
    groups = similar_groups(offers)
    ranked = []
    for index, offer in enumerate(offers):
        if groups[index] == index:  # une ligne par poste : les annonces semblables comptent une fois
            ranked.append((dec_score(offer, program["technologies"]), offer))
    ranked.sort(key=lambda item: (-item[0].total, item[1].title))
    print()
    print(f"Score « étudiant du DEC » ({program['nom']}) :")
    for score, offer in ranked[:count]:
        place = offer.city or offer.location or "lieu non précisé"
        print(f"  {score.total:3}/100  {offer.original_title or offer.title} ({offer.employer or 'employeur non précisé'}, {place})")
        print(f"          {' · '.join(score.parts)}")
    print(f"Liste des technologies du programme : {program['source']}")


def previous_date_from_file(path: Path) -> str | None:
    """Date de la collecte précédente, écrite dans un offres.json (ou None)."""
    try:
        changes = json.loads(path.read_text(encoding="utf-8")).get("changes_since_previous")
        return str(changes["previous_generated_at"]) if changes else None
    except (OSError, ValueError, AttributeError, TypeError, KeyError):
        return None


def write_news_summary(args: argparse.Namespace, offers: list[AggregatedOffer], previous_date: str | None) -> None:
    """Résumé des nouvelles offres (nouveautes.py) : à l'écran et dans rapport-nouveautes.md."""
    profile = build_profile(read_cv(args.cv)) if args.cv else None
    text = build_news_summary(offers, previous_date, load_program()["technologies"], profile,
                              args.cv.name if args.cv else "", top=args.nb_offres)
    print()
    print(text)
    path = (args.depuis.parent if args.depuis else args.sortie.parent) / "rapport-nouveautes.md"
    path.write_text(text, encoding="utf-8")
    print(f"Résumé enregistré dans : {path} (fichier personnel, jamais envoyé dans Git)")


def changes_text_from_file(path: Path, offers: list[AggregatedOffer]) -> str:
    """Phrase sur les nouveautés, lue dans un offres.json (option --depuis)."""
    try:
        changes = json.loads(path.read_text(encoding="utf-8")).get("changes_since_previous")
        return describe_changes(offers, str(changes["previous_generated_at"])) if changes else ""
    except (OSError, ValueError, AttributeError, TypeError, KeyError):
        return ""


def clean_cache_after_collection(args: argparse.Namespace, offers: list[AggregatedOffer], report: dict[str, object]) -> None:
    """Ménage du cache, seulement après une collecte complète et sans erreur."""
    searches = report["guichet_searches"]
    complete = (
        not args.sans_fiches
        and args.max_fiches is None
        and not report["errors"]
        and searches
        and all(search["collected"] == search["announced_total"] or search["announced_total"] is None for search in searches)
    )
    if not complete:
        print("Cache non nettoyé : il faut une collecte complète, avec toutes les fiches et sans erreur.")
        return
    current_ids = {
        record.source_id for offer in offers for record in offer.source_records if record.source == "Guichet-Emplois"
    }
    removed = clean_cache(args.cache_fiches, current_ids)
    print(f"Cache nettoyé : {removed} fiche(s) d'offres disparues retirée(s).")


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    filters = Filters(
        city=args.ville,
        region=args.region,
        technology=args.techno,
        level=args.niveau,
        stages_only=args.stages,
        salary_min=args.salaire_min,
        salary_unit=args.unite_salaire,
        employer=args.employeur,
    )

    if args.depuis:
        # Aucune requête réseau : on relit une collecte déjà faite.
        try:
            offers = load_offers(args.depuis)
        except (OSError, ValueError) as error:
            raise SystemExit(f"Impossible de lire {args.depuis} : {error}")
        report = None
        collection_date = collected_on(args.depuis)
        changes_text = changes_text_from_file(args.depuis, offers)
        previous_date = previous_date_from_file(args.depuis)
        print(f"{len(offers)} offres relues depuis {args.depuis} (aucun téléchargement).")
    else:
        offers, report = collect(args)
        collection_date = datetime.now().date().isoformat()
        # Comparaison avec le offres.json précédent, avant qu'il soit remplacé.
        previous = load_previous(args.sortie)
        changes = compare_with_previous(previous, offers) if previous else None
        report["changes"] = changes
        changes_text = ""
        previous_date = changes.previous_date if changes else None
        if changes:
            print_changes(changes, bool(report["errors"]))
            changes_text = describe_changes(offers, changes.previous_date)

    if not offers:
        print("Aucune offre ne correspond aux critères.")
        return

    summary = build_summary(offers)
    print_summary(summary)

    selected = filter_offers(offers, filters)
    print(f"\nOffres affichées ({filters.describe()}) : {len(selected)} sur {len(offers)}")
    if not args.resume_seulement and not args.cv:
        for offer in selected:
            print_offer(offer)
    if args.cv:
        compare_cv(args, selected, filters)
    if args.lettre:
        verify_letter(args, offers)

    print()
    if report is not None and not args.sans_sauvegarde:
        save_json(args, offers, report, summary)
        history = args.sortie.parent / "historique-collectes.csv"
        postings = report["postings"] or {}
        append_history(history, len(offers), report["changes"], int(postings.get("read", 0)), len(report["errors"]))
        print(f"Historique des collectes : {history}")
    if report is not None and args.nettoyer_cache:
        clean_cache_after_collection(args, offers, report)
    if args.score_dec:
        print_dec_ranking(selected, args.nb_offres)
    if args.nouveautes:
        write_news_summary(args, selected, previous_date)
    if args.csv:
        write_csv(selected, args.csv)
        print(f"CSV pour Excel enregistré dans : {args.csv} ({len(selected)} offres)")
    # La page est recréée à chaque lancement, à côté du offres.json utilisé : il suffit
    # de rafraîchir le navigateur (F5) pour voir la dernière collecte.
    default_page = (args.depuis.parent if args.depuis else args.sortie.parent) / "offres.html"
    open_data_file = default_page.parent / "donnees-ouvertes.json"
    if args.donnees_ouvertes:
        try:
            update_open_data(open_data_file, months=args.donnees_ouvertes)
        except (OSError, ValueError, KeyError) as error:
            # Les offres et la page restent utilisables : seule la tendance manque.
            print(f"ATTENTION : données ouvertes non lues ({error}). La tendance garde les mois déjà lus.")
    page, page_offers = None, offers
    if args.html is not None:
        page, page_offers = (default_page if args.html is True else args.html), selected
    elif not args.sans_html and not args.sans_sauvegarde:
        page = default_page
    if page is not None:
        # Onglet Statistiques : nombre d'offres à chaque jour de collecte (historique-collectes.csv).
        history = read_history(default_page.parent / "historique-collectes.csv")
        # Tendance sur plusieurs mois (données ouvertes), si --donnees-ouvertes a déjà été lancé une fois.
        open_data = load_open_data(open_data_file)
        write_html(page_offers, page, generated_on=collection_date, changes_text=changes_text, history=history,
                   trend=open_data_for_page(open_data))
        print(f"Page mise à jour : {page} ({len(page_offers)} offres). Rafraîchissez le navigateur (F5) si elle est déjà ouverte.")


if __name__ == "__main__":
    main()
