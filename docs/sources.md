# Sources des offres

Les consignes demandent **au moins cinq sources distinctes étudiées dans le projet collaboratif** (section 4.1). L'application en utilise cinq, plus les données ouvertes du Guichet-Emplois pour les tendances. Les liens « Étudiée par » pointent vers le dépôt commun `jobs-insights` (privé, réservé à la classe).

| # | Source | Étudiée par (projet collaboratif) | Méthode | Règles respectées |
|---|---|---|---|---|
| 1 | **Guichet-Emplois** (et ses partenaires : Jobillico, Talent.com, Québec emploi…) | [Inventaire de la classe](https://github.com/chergreg/jobs-insights/blob/main/livrables/01-inventaire-des-sites/inventaire.md) et presque tous les dossiers | Pages de résultats HTML (14 codes CNP des TI, Québec), puis fiche de chaque offre (balisage RDFa) | `robots.txt` ; 5 s entre deux pages ; fiches gardées en cache |
| 2 | **Remotive** | [Hugo](https://github.com/chergreg/jobs-insights/blob/main/equipe/hugo/01-inventaire-des-sites/sites.md), Ferdinand, Mamadou, Kandet | API publique JSON | Au plus 4 appels par jour (cache de 24 h) ; lien vers l'offre sur Remotive |
| 3 | **Jobicy** | [Hugo](https://github.com/chergreg/jobs-insights/blob/main/equipe/hugo/01-inventaire-des-sites/sites.md) (« API REST v2 (gratuite) ») | API publique JSON, offres à distance ouvertes au Canada | Au plus 1 requête par seconde, un passage par heure (cache d'une heure) ; Jobicy cité avec un lien vers chaque offre |
| 4 | **Greenhouse** (pages carrières d'employeurs) | [Rayan](https://github.com/chergreg/jobs-insights/blob/main/equipe/rayan/01-inventaire-des-sites/sites.md) et l'[inventaire de la classe](https://github.com/chergreg/jobs-insights/blob/main/livrables/01-inventaire-des-sites/inventaire.md) | API publique JSON (`boards-api.greenhouse.io`), 9 employeurs | Sans clé ; aucune interdiction ; `robots.txt` permis ; cache d'une heure |
| 5 | **Lever** (pages carrières d'employeurs) | [Rayan](https://github.com/chergreg/jobs-insights/blob/main/equipe/rayan/01-inventaire-des-sites/sites.md) et l'[inventaire de la classe](https://github.com/chergreg/jobs-insights/blob/main/livrables/01-inventaire-des-sites/inventaire.md) | API publique JSON (`api.lever.co`), 3 employeurs | La documentation de Lever dit : « These jobs may be scraped by third parties » ; cache d'une heure |
| + | **Données ouvertes du Guichet-Emplois** (tendance sur 12 mois) | [Rayan](https://github.com/chergreg/jobs-insights/blob/main/equipe/rayan/01-inventaire-des-sites/sites.md) | Fichiers CSV mensuels d'open.canada.ca, lus en continu | Licence du gouvernement ouvert – Canada, citée dans la page |

Les employeurs de Greenhouse et de Lever sont dans [`pages_carrieres.json`](../03-amelioration-preuve-de-concept/pages_carrieres.json). On peut en ajouter sans toucher au code.

Chaque offre garde sa provenance : la source, le site d'origine (par exemple Jobillico pour une offre lue sur le Guichet-Emplois) et le lien vers l'offre originale.

## Volume (collecte du 2 décembre 2026, 22 minutes, aucune erreur)

| Source | Annonces |
|---|---|
| Guichet-Emplois | 1 922, dont 1 764 d'un seul annonceur de masse (Workada, via Talent.com) |
| Greenhouse | 106 |
| Jobicy | 50 |
| Lever | 29 |
| Remotive | 6 |
| **Total** | **2 113 annonces ; 349 sans l'annonceur de masse** |

Depuis la fin novembre, le Guichet-Emplois annonce environ 2 700 offres TI au Québec au lieu de 180, à cause d'un seul employeur qui répète une dizaine d'annonces dans des centaines de villes. L'application le repère (« annonceur de masse » : plus de 30 annonces), lit peu à peu ses fiches et le masque par défaut dans la page. Le détail est dans la [note](../03-amelioration-preuve-de-concept/note-livrable-3.md).

## Sources écartées

| Site | Raison |
|---|---|
| Jobboom, Jobillico, Talent.com | Les conditions d'utilisation interdisent les robots ou la republication. Leurs offres arrivent quand même par le Guichet-Emplois, qui les republie. |
| Québec emploi | Conditions d'utilisation : « Il est interdit d'avoir recours à des robots ». |
| Welcome to the Jungle | Conditions du 27 avril 2026 : extraction automatisée (« scraping ») et republication interdites. L'API utilisée par Ferdinand ne renvoyait plus d'offres le 1er décembre 2026. |
| Himalayas | Affichage permis sur son propre site, mais pas de transmission à d'autres sites ; offres surtout mondiales. |
| Adzuna | Possible avec une clé personnelle (Rayan), mais pas nécessaire : les cinq sources ci-dessus suffisent. |
| Indeed, Monster, Workopolis, CareerBeacon | Réponse 403 ou robots refusés. Aucun contournement. |
| SmartRecruiters | Le `robots.txt` interdit l'API. |
