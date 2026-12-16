# Assistant de recherche d'emploi et de stage en informatique au Québec

Projet final du cours 420-SV2-OQ (Collège O'Sullivan de Québec), par Kandet Mamoudou Bangoura.

L'application rassemble les offres d'emploi et de stage en informatique au Québec, venant de cinq sources. On peut les chercher et les filtrer dans une page Web. Elle compare ensuite un CV avec les offres et aide à préparer une candidature pour l'offre choisie : un CV réorganisé pour cette offre et une lettre de présentation proposée.

Elle tourne entièrement sur l'ordinateur. Il n'y a ni compte, ni clé d'API, ni service d'intelligence artificielle externe. Le CV et la lettre ne sont jamais envoyés sur Internet. Toutes les analyses suivent des règles écrites dans le code, qu'on peut expliquer et vérifier.

C'est la suite de mon travail dans le projet de classe `jobs-insights` (livrables 1 à 3). Les parties reprises des autres étudiants sont listées plus bas.

## Le parcours en 5 étapes

La page suit les étapes d'une recherche d'emploi :

1. **Offres** : la liste des offres, avec des filtres (région, ville, technologie, niveau, stage, salaire, mode de travail, langue de l'annonce…), le tri, une fiche détaillée par offre et un onglet « Statistiques ».
2. **Mon profil** : on dépose son CV (PDF, Word ou texte). La page affiche ce qu'elle en a compris : technologies, compétences, années d'expérience, langues, recherche de stage. Le texte reste modifiable si quelque chose manque.
3. **Offres pour moi** : les offres sont classées selon le CV, avec une note sur 100. On voit pour chaque offre les technologies en commun et celles qui manquent.
4. **Ma candidature** : pour l'offre choisie, la page donne
   - les points forts du CV, ce qui est à améliorer et des modifications concrètes à faire ;
   - un **CV adapté**, c'est-à-dire le même CV réorganisé pour mettre en premier ce que l'offre demande, sans rien ajouter ;
   - une **lettre proposée**, faite à partir de l'offre et du CV, en anglais si l'annonce est en anglais. Ce que la page ne peut pas savoir reste [entre crochets] ;
   - la vérification d'une lettre existante ;
   - le téléchargement du CV adapté et de la lettre en Word (.docx).
5. **Mes candidatures** : le suivi des offres retenues (statut, note), exportable en CSV.

Le bouton **« Mettre à jour les offres »** relance la collecte depuis la page.

## Installation

Il faut **Python 3.12 ou plus récent** ([python.org](https://www.python.org/downloads/)). Pendant l'installation, cochez « Add python.exe to PATH ».

L'application utilise surtout la bibliothèque standard de Python. Une seule bibliothèque est à installer, pour lire les CV en PDF. Elle est notée dans [`requirements.txt`](requirements.txt) :

```powershell
pip install -r requirements.txt
```

Sans `pypdf`, tout fonctionne sauf la lecture des PDF. La page le dit et propose d'utiliser un fichier Word ou texte.

[Node.js](https://nodejs.org/) n'est pas nécessaire pour utiliser l'application. Il sert seulement à une partie des tests : ceux qui comparent le JavaScript de la page avec Python. Sans Node.js, ces tests sont sautés.

Pour récupérer le projet :

```powershell
git clone https://github.com/kabangoura/jobs-insights-kandet.git
cd jobs-insights-kandet
```

## Démarrer

**Double-cliquez sur `Demarrer.cmd`.** Ce fichier lance le petit serveur local (`application/serveur.py`), puis ouvre la page `http://127.0.0.1:8000` dans le navigateur. Pour arrêter, fermez la fenêtre « Offres TI - serveur ».

**La première fois**, il n'y a pas encore de collecte sur l'ordinateur. La page montre alors l'échantillon livré avec le dépôt ([`application/echantillon.json`](application/echantillon.json) : des offres récentes des cinq sources). On peut donc essayer tout le parcours (profil, classement, candidature) tout de suite. Le bouton « Mettre à jour les offres » lance une vraie collecte, qui prend environ 20 minutes la première fois, parce que le Guichet-Emplois demande 5 secondes entre deux pages (`robots.txt`). La progression s'affiche dans la page. Les collectes suivantes sont plus rapides grâce au cache.

On peut aussi tout faire dans un terminal, depuis le dossier `application` :

```powershell
cd application
python serveur.py                                          # même chose que Demarrer.cmd (http://127.0.0.1:8000)
python main.py                                             # collecte + offres.json + offres.html
python main.py --depuis echantillon.json                   # offres.json + offres.html à partir de l'échantillon, sans rien télécharger
python main.py --depuis offres.json --cv cv-exemple.txt    # classement des offres pour un CV fictif, sans rien télécharger
python main.py --help                                      # toutes les options
```

La page `offres.html` peut aussi s'ouvrir d'un double-clic, sans serveur. Il manque alors deux choses : le bouton de mise à jour et la lecture des PDF.

## Configuration

Il n'y a rien à configurer pour commencer : pas de clé, pas de compte, pas de fichier `.env`. Ce qu'on peut changer :

| Quoi | Où |
|---|---|
| Employeurs suivis sur Greenhouse et Lever | [`application/pages_carrieres.json`](application/pages_carrieres.json). Ajouter une ligne avec la plateforme et le jeton (la fin de l'adresse de la page carrières). Pas de code à modifier. |
| Cours et technologies du DEC, pour le score « étudiant du DEC » | [`application/programme_dec.json`](application/programme_dec.json) (programme 420.B0 d'O'Sullivan de Québec) |
| Mots-clés, province, domaines, sources à ignorer, nombre de fiches lues | options de `main.py` (`--terme`, `--province`, `--tous-domaines`, `--sans-remotive`, `--sans-autres-sources`, `--max-fiches`…) |
| Port du serveur | `python serveur.py --port 8080` |
| Collecte automatique chaque jour (facultatif) | `application/planifier-collecte.ps1` crée une tâche planifiée Windows qui lance `collecte-reguliere.ps1`. Rien n'est planifié par défaut. |

Les délais entre les requêtes (5 s pour le Guichet-Emplois, 1,5 s pour Jobicy, Greenhouse et Lever) sont fixés dans le code. On ne doit pas les réduire.

## Données et mise à jour

- `offres.json` contient toutes les offres de la dernière collecte, avec la provenance de chaque champ. `offres.html` est la page, recréée à chaque collecte. Ces deux fichiers ne sont pas dans Git : ils se recréent.
- `cache/` garde les fiches déjà lues. Une collecte suivante ne relit que les nouvelles fiches, et celles dont la date limite est passée alors que l'offre est toujours en ligne (l'employeur a souvent repoussé la date).
- `historique-collectes.csv` garde une ligne par collecte (offres, nouvelles, disparues, erreurs). La page en tire les nouveautés et l'onglet « Statistiques ».
- Si une source est en panne, les autres continuent, et l'avertissement le dit en mots simples. Si aucune source ne répond, rien n'est écrasé : les offres de la collecte précédente restent.
- Depuis la fin novembre 2026, un seul employeur publie près de 1 900 annonces répétées sur le Guichet-Emplois. Ces « annonceurs de masse » (plus de 30 annonces) sont repérés automatiquement et masqués par défaut dans la page. Une case permet de les afficher.

Collecte du 15 décembre 2026 : 2 225 annonces (Guichet-Emplois 2 038, Greenhouse 111, Jobicy 46, Lever 27, Remotive 3). Sans l'annonceur de masse, il reste 302 annonces. C'est la collecte utilisée pour la [validation avec mon cas réel](docs/validation-cas-reel.md).

## Architecture

```
 Sources                     Collecte (Python)                 Traitement                     Sortie
 ───────                     ─────────────────                 ──────────                     ──────
 Guichet-Emplois ──────────► guichet.py + fiches.py ─┐
 Remotive (API JSON) ──────► remotive.py ────────────┤        normalisation.py (villes,
 Jobicy (API JSON) ────────► autres_sources.py ──────┼──────► salaires, dates), regions.py
 Greenhouse, Lever (API) ──► autres_sources.py ──────┘        fusion.py (doublons)            offres.json
                             (collecte.py : requêtes,         competences.py (technologies,  ─────────────►
                              cache, délais, reprises)        expérience, niveau)             interface.py
                                                              analyse.py (stages)             └► offres.html
                                                              semblables.py, historique.py
                                                                                                 │
 Navigateur  ◄─────────── serveur.py (127.0.0.1 seulement) : la page, le bouton de mise à jour, la lecture des PDF
     │
     └─ dans la page (JavaScript) : filtres et statistiques (interface_stats.js), CV et lettre (interface_cv.js),
        CV adapté, lettre proposée et fichier Word (interface_candidature.js), suivi (interface_suivi.js, stockage du navigateur)
```

Le principe de base : **Python collecte et prépare les données, la page fait le reste dans le navigateur.** Les règles de reconnaissance des technologies et des compétences sont écrites une seule fois, en Python (`competences.py`), puis copiées dans la page. Des tests vérifient que la page et Python donnent exactement les mêmes résultats.

Les modules du dossier `application/` :

| Rôle | Fichiers |
|---|---|
| Point d'entrée | `main.py` (ligne de commande), `serveur.py` (serveur local), `../Demarrer.cmd` |
| Collecte | `guichet.py` (pages de résultats), `fiches.py` (fiches RDFa, cache, annonceurs de masse), `remotive.py`, `autres_sources.py` (Jobicy, Greenhouse, Lever), `donnees_ouvertes.py` (tendance sur 12 mois), `collecte.py` (requêtes communes) |
| Modèle et traitement | `modele.py` (modèle de données), `normalisation.py`, `regions.py`, `fusion.py`, `semblables.py`, `competences.py`, `analyse.py`, `texte.py`, `historique.py`, `nouveautes.py` |
| Recherche | `filtres.py`, `export.py` (CSV), `score_dec.py` |
| CV et candidature | `candidature.py` (profil du CV, note, conseils), `lettre.py` (vérification d'une lettre) |
| Page Web | `interface.py` (assemble `offres.html`), `interface_modele.html`, `interface_*.js` |
| Tests | `test_*.py` (339 tests, hors ligne), `fixtures.py` (fausses pages et réponses) |

Le modèle de données (`modele.py`) garde, pour chaque offre, les annonces d'origine (`SourceRecord`) et l'offre regroupée (`AggregatedOffer`). Une information absente reste vide : rien n'est deviné. Le dossier [`format-commun/`](format-commun/README.md) convertit ces offres au modèle `JobOffer` proposé par Gregory pour la classe.

## Sources

| Source | Méthode | Règles respectées |
|---|---|---|
| [Guichet-Emplois](https://www.guichetemplois.gc.ca/), avec les offres de ses partenaires (Jobillico, Talent.com, Québec emploi…) | Pages de résultats HTML par codes CNP des métiers TI, puis fiches (balises RDFa) | 5 s entre deux requêtes (`robots.txt`), cache des fiches |
| [Remotive](https://remotive.com/) | API publique JSON | Au plus une fois par jour (cache de 24 h) |
| [Jobicy](https://jobicy.com/) | API publique JSON | Au plus une requête par seconde, cache d'une heure |
| Greenhouse | API publique des pages carrières de 9 employeurs | Cache d'une heure |
| Lever | API publique des pages carrières de 3 employeurs | Cache d'une heure |
| [Données ouvertes du Guichet-Emplois](https://open.canada.ca/data/fr/dataset/ea639e28-c0fc-48bf-b5dd-b8899bd43072) | Fichiers CSV mensuels | Licence du gouvernement ouvert – Canada |

Les cinq sources figurent dans l'inventaire des sites fait par la classe. Le détail, avec les liens, est dans [`docs/sources.md`](docs/sources.md). Certains sites sont écartés parce que leurs conditions d'utilisation l'interdisent (Québec emploi, Jobboom, Jobillico, Talent.com, Welcome to the Jungle) ou parce qu'ils refusent les robots (Indeed, Monster, Workopolis). Les offres de plusieurs d'entre eux arrivent quand même par le Guichet-Emplois.

## Contributions réutilisées du projet collaboratif

| Élément | Origine | Où |
|---|---|---|
| Pagination du Guichet-Emplois par codes CNP, offres des partenaires, déduplication | Mon livrable 2 | `guichet.py`, `fusion.py` |
| Lecture des balises RDFa des fiches, HTML des partenaires encodé deux fois | Hugo et Mamadou | `fiches.py` |
| Liste des technologies sans faux positifs (pas de « C » seul, pas de « Vue » dans « vue d'ensemble ») | Hugo (`TECH_PATTERNS`) | `competences.py` |
| Cache des fiches sur disque | Gregory et Mamadou | `fiches.py` |
| Inventaire des sources (Remotive, Jobicy, Greenhouse, Lever, données ouvertes) | Hugo, Rayan, Ferdinand, Mamadou et l'inventaire de la classe | `docs/sources.md` |
| Modèle commun `JobOffer` | Gregory | `format-commun/` |
| Bouton pour lancer la collecte depuis la page | Idée vue en classe | `serveur.py` |

J'ai réécrit ces idées avec la bibliothèque standard de Python (sans BeautifulSoup ni Pydantic). Le détail et les liens sont dans la [note du livrable 3](application/note-livrable-3.md).

## Tests

```powershell
cd application
python -m unittest discover -p "test_*.py"
```

Les 339 tests de l'application tournent hors ligne, en environ 20 secondes : ils utilisent de fausses pages et de fausses réponses (`fixtures.py`). Ils vérifient entre autres :
- que le CV adapté contient exactement les mêmes mots que le CV ;
- que la page et Python donnent les mêmes notes et les mêmes conseils ;
- que le fichier Word produit par la page se relit ;
- que les scripts de la page sont valides ;
- qu'aucun CV ni aucune lettre ne peut être publié par Git.

Deux autres dossiers ont leurs propres tests : `format-commun` (12 tests) et `livrables/02-preuve-de-concept-scraping` (33 tests). On les lance de la même façon, depuis leur dossier.

## Confidentialité

- Le CV et la lettre restent dans le navigateur. Pour un PDF, le fichier est lu par le serveur local, sur le même ordinateur, puis oublié.
- Le serveur n'écoute que sur `127.0.0.1` et refuse les demandes venant d'autres sites.
- Le dossier `personnel/` et tous les fichiers `.pdf` et `.docx` sont exclus de Git. Seuls des exemples fictifs sont publiés (`cv-exemple.txt`, `cv-exemple.pdf`, `lettre-exemple.txt`), et un test le vérifie.

## Limites

- L'analyse du CV repose sur des règles et des listes de mots. Une compétence écrite autrement, ou absente de la liste, n'est pas reconnue. La page montre ce qu'elle a compris pour qu'on puisse corriger.
- La note sur 100 compare des mots-clés. Elle ne juge pas la qualité d'une expérience.
- La lettre proposée est un point de départ. Elle doit être complétée et relue. Dans une lettre en anglais, les phrases citées du CV restent dans la langue du CV.
- Beaucoup d'offres du Guichet-Emplois n'ont pas de description complète (elle est seulement sur le site d'origine). Elles sont alors plus difficiles à noter.
- Une collecte complète prend environ 20 minutes, à cause des délais imposés par le Guichet-Emplois.
- Le classement ne tient pas compte de la date limite : une offre qui expire demain peut être en tête. La carte l'indique (« Expire dans 2 j », « Expirée »), et la case « Cacher les offres expirées » les retire de la liste.
- Les limites vues avec mon propre CV sont détaillées dans le [bilan de validation](docs/validation-cas-reel.md).

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| [`application/`](application/) | L'application : code, tests, exemples fictifs, [note de développement](application/note-livrable-3.md) et [plan de travail](application/plan.md) |
| [`docs/`](docs/) | [Consignes](docs/consignes-projet-final-420-SV2-OQ.pdf), [plan du projet final](docs/plan-projet-final.md), [sources](docs/sources.md), [diapositives](docs/presentation-projet-final.pptx), [scénario de démonstration](docs/scenario-demo.md), [bilan de validation avec mon cas réel](docs/validation-cas-reel.md) |
| [`format-commun/`](format-commun/README.md) | Conversion des offres au format commun de la classe. À part de l'application |
| [`livrables/`](livrables/) | [Livrable 1](livrables/01-inventaire-des-sites/sites.md) (inventaire des sites) et [livrable 2](livrables/02-preuve-de-concept-scraping/compte-rendu-livrable-2.md) (premier prototype) |
| `personnel/` | Mon CV et ma lettre pour les essais. Dossier ignoré par Git : rien n'y est publié |
| `Demarrer.cmd` | Lancement d'un double-clic |
