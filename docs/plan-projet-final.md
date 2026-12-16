# Plan de travail — projet final (420-SV2-OQ)

Projet : **Assistant de recherche d'emploi et de candidature** ([consignes](consignes-projet-final-420-SV2-OQ.pdf)).
Remise : **mercredi 16 décembre 2026 à 8 h**, présentation orale le même jour.
Évaluation : 80 points (enseignant) + 20 points (pairs). La qualité du français compte (0,5 % par faute, jusqu'à 10 %).

Principe de travail, gardé depuis le début du projet : pour chaque ajout, **essai sur les vraies données d'abord**, puis l'ajout, les tests hors ligne et un commit.

## 1. Point de départ (1er décembre)

| Critère (points) | Déjà fait | À faire |
|---|---|---|
| 1. Collecte (10) | Guichet-Emplois, Remotive, Jobicy, pages carrières Greenhouse et Lever ; bouton « Mettre à jour » ; erreurs gérées ; cache et délais respectés | Atteindre **5 sources étudiées dans le projet collaboratif** (Jobicy, Greenhouse et Lever n'ont pas été étudiés par la classe) |
| 2. Traitement (10) | Normalisation, doublons (aussi entre sources), rien n'est deviné, provenance, régions, salaires, langue, mode de travail | Expliquer le modèle de données et son lien avec le `JobOffer` du projet collaboratif |
| 3. Recherche et filtres (10) | 12 filtres, tri, suivi des candidatures, lien d'origine, statistiques | Une fiche détaillée de l'offre |
| 4. Analyse du CV (10) | CV en .docx, .txt ou collé ; note sur 100 expliquée ; technologies en commun et manquantes | Lire un CV en PDF ; vérifier le classement avec un vrai CV |
| 5. Aide à la candidature (15) | Suggestions pour le CV ; vérification d'une lettre | Une version adaptée du CV et une lettre proposée pour l'offre choisie, à télécharger |
| 6. Architecture et qualité (10) | Serveur local, `Demarrer.cmd`, sécurité, 284 tests | Une seule application avec un parcours clair (le dossier s'appelait encore `03-amelioration-preuve-de-concept`) |
| 7. Validation (5) | Essais documentés | Le cas réel avec mon CV et ma lettre, et un bilan anonymisé |
| 8. GitHub et documentation (10) | Dépôt individuel, commits réguliers | Accès de l'enseignant ; README d'application (installation, configuration, architecture, contributions réutilisées) |
| Présentation (20, pairs) | — | Diapositives, scénario de démonstration, répétition |

## 2. Lots de travail

### Lot 0 — Mise en place (1er décembre) ✅
- Consignes et plan dans `docs/`.
- Enseignant invité comme collaborateur (invitation envoyée le 30 novembre, en attente d'acceptation).
- Dossier `personnel/` pour mon CV et ma lettre, ignoré par Git (un test le vérifie).

### Lot 1 — Cinq sources étudiées en classe (2 au 4 décembre)
- Déjà en place : Guichet-Emplois, Remotive.
- À essayer : Welcome to the Jungle (étudiée par Ferdinand, API publique) et Adzuna (étudiée par Rayan, clé gratuite gardée hors du dépôt).
- À demander à l'enseignant : Jobboom, Jobillico et Talent.com, dont les conditions d'utilisation interdisent les robots ou la republication ; et si Jobicy et les ATS (Greenhouse, Lever) peuvent compter.

### Lot 2 — Interface en parcours (3 au 8 décembre)
Cinq étapes visibles : **Offres** (avec une fiche détaillée), **Mon profil** (CV importé ou saisi, ce que le programme a compris), **Offres pour moi** (classement expliqué), **Ma candidature** (lot 3), **Mes candidatures** (suivi et statistiques). Plus de lisibilité : en-tête allégé, filtres repliables, états vides et messages d'erreur clairs, vérification au téléphone, en mode sombre et au clavier.

Avancement (2 décembre) : CV en PDF ✅ ; cinq étapes, états vides, en-tête allégé, téléphone et mode sombre ✅. Fiche détaillée, filtres repliables et clavier ✅ (2 décembre) : lot 2 terminé.

### Lot 3 — Aide à la candidature (5 au 10 décembre) ✅
- CV : points forts, manques, modifications concrètes, et une version adaptée à l'offre (même contenu, réorganisé), sans jamais ajouter une compétence, une expérience ou un diplôme absent du CV.
- Lettre : vérification d'une lettre existante, et une lettre proposée à partir du CV et de l'offre, avec des passages à compléter quand l'information manque.
- Téléchargement en Word (.docx).

Avancement (9 décembre) : analyse, CV adapté, lettre proposée (français, ou anglais si l'annonce est en anglais) et fichier Word ✅ : lot 3 terminé.

### Lot 4 — Application unifiée (9 au 12 décembre) ✅
Renommer le dossier de l'application, ranger les livrables 1 et 2 à part, tout le parcours dans l'application, et revoir la stabilité (source en panne, CV vide ou illisible, première collecte).

Avancement (9 décembre) : dossier renommé `application/`, livrables 1 et 2 rangés dans `livrables/` ; stabilité vérifiée en vrai (première utilisation sans données, Internet coupé, une seule source en panne, CV vides ou abîmés) : lot 4 terminé.

### Lot 5 — Validation avec mon cas réel (10 au 15 décembre) ✅
Les six étapes des consignes avec mon CV et ma lettre (dans `personnel/` seulement), puis un bilan anonymisé dans `docs/`.

Avancement (15 décembre) : parcours complet sur la collecte du jour, bilan dans [validation-cas-reel.md](validation-cas-reel.md). Deux défauts trouvés et corrigés (CV adapté mal découpé pour mon CV en PDF, dates limites périmées dans le cache des fiches) : lot 5 terminé.

### Lot 6 — Documentation, langue et présentation (12 au 15 décembre) ✅
README d'application, relecture du français, diapositives selon le plan imposé, scénario de démonstration avec une solution de secours sans Internet. Version finale gelée le 15 au soir.

Avancement (9 décembre) : README de l'application ✅ ; diapositives selon le plan imposé (`presentation-projet-final.pptx`, 11 diapositives avec notes) ✅ ; scénario de démonstration avec solutions de secours (`scenario-demo.md`) ✅. Avancement (15 décembre) : corrections du rapport d'analyse formative (échantillon multi-sources, `requirements.txt`, chiffres harmonisés, sécurité de l'export CSV), diapositive du bilan et README mis à jour après le lot 5 : lot 6 terminé.

## 3. Décisions en attente
- Sources : réglé. Les cinq sources sont dans l'inventaire de la classe (voir [sources.md](sources.md)). Welcome to the Jungle est écarté (conditions d'utilisation) ; Adzuna n'est pas nécessaire.
- Format de mon CV (PDF ou Word).
- IA : règles explicables sans service externe (proposé) ou service en ligne.
- Renommage du dossier de l'application.
