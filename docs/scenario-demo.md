# Scénario de la présentation et de la démonstration

Présentation du mercredi 16 décembre 2026. Diapositives : [`presentation-projet-final.pptx`](presentation-projet-final.pptx). Les notes de présentation sont sous chaque diapositive.

Durée : **10 minutes**, démonstration comprise. La démonstration est au centre, comme le demandent les consignes. Il faut parler vite sur les diapositives (les notes sont courtes) et ne rien relancer de long pendant la démo.

| Temps | Diapositives | Contenu |
|---|---|---|
| 0:00 | 1 à 3 | La solution : objectifs, approche, parcours en 5 étapes (1 min 15) |
| 1:15 | 4 et 5 | Architecture et ce que je reprends de la classe (1 min) |
| 2:15 | 6 et 7 | Collecte et traitement (1 min) |
| 3:15 | 8 | **Démonstration** : offres, filtres, CV, classement (3 min) |
| 6:15 | 9 | **Démonstration** : aide à la candidature (2 min 15) |
| 8:30 | 10 et 11 | Bilan (1 min), puis questions |

Il reste environ 30 secondes de marge. Si je suis en retard, je passe vite sur les diapositives 5 et 7.

## Prêt depuis le 15 décembre

- Collecte complète du 15 décembre (2 225 annonces, aucune erreur), avec les dates limites relues : la page `application/offres.html` est à jour.
- Tests : 339 OK.
- Mon CV et ma lettre sont dans `personnel/`, en PDF et en Word. Les coordonnées sont des exemples.
- Offre réelle de la démonstration : **Intern - Fullstack Developer (Python - Summer 2027)**, chez AlayaCare (la chercher avec « AlayaCare »).

## Le matin

1. Double-cliquer sur `Demarrer.cmd`, vérifier que la page s'affiche.
2. Fermer les autres fenêtres et agrandir le texte du navigateur (Ctrl et +) pour qu'on lise bien au projecteur.
3. Garder ouverts : la présentation, la page, et le dossier `personnel/` (pour déposer le CV).
4. **Ne pas relancer la collecte** : elle prend au moins 20 minutes, et le Guichet-Emplois était très lent le 15 au soir.

## Déroulement de la démonstration

**Partie 4 : exploration, recherche et classement** (3 min)

1. Montrer l'en-tête (nombre d'offres, date de la collecte) et le bouton **« Mettre à jour les offres »**, sans le lancer.
2. Filtres : choisir **Niveau : débutant**, puis cocher **Stages** : il reste le stage d'AlayaCare. Ouvrir sa **fiche détaillée** quelques secondes.
3. Étape **Mon profil** : déposer mon CV en PDF, puis « Analyser mon CV ». Lire ce que la page a compris (technologies, langues, recherche de stage).
4. Étape **Offres pour moi** : les offres classées avec la note sur 100. Montrer les technologies en commun et celles qui manquent, et dire franchement qu'un poste senior est 6e : la note tient peu compte du niveau.

**Partie 5 : aide à la candidature** (2 min 15)

1. Sur le stage d'AlayaCare (8e), cliquer sur **« Préparer ma candidature »**.
2. **Mon CV et cette offre** : un point fort et un point à améliorer (Vue.js, CI/CD absents du CV).
3. **CV adapté** : la liste des changements. Insister : ce sont exactement les mots de mon CV, dans un autre ordre.
4. **Lettre proposée** (en anglais, comme l'annonce) : les passages [entre crochets]. Puis « Télécharger en Word (.docx) ».

## Si quelque chose ne marche pas

| Problème | Solution |
|---|---|
| Pas d'Internet en classe | Rien à changer : la démonstration utilise les offres déjà collectées, et la page fonctionne sans Internet. |
| Le serveur ne démarre pas | Ouvrir `application/offres.html` d'un double-clic. Tout fonctionne, sauf le bouton de mise à jour et la lecture des PDF : déposer alors le CV en Word (.docx). |
| Le CV n'est pas bien lu | Coller le texte du CV dans la zone de texte, puis « Analyser mon CV ». |
| L'ordinateur ne fonctionne pas | Les diapositives 8 et 9 contiennent des captures de chaque étape. |

## Questions possibles

- **Pourquoi pas d'intelligence artificielle ?** Le CV contient des données personnelles, et je voulais que chaque résultat s'explique. Les règles montrent toujours ce qu'elles ont compris, et on peut corriger.
- **Comment savez-vous que le CV adapté n'invente rien ?** Un test compare les mots du CV adapté avec ceux du CV : ils doivent être exactement les mêmes. La lettre ne cite du CV que des phrases qui y sont, et un test le vérifie aussi.
- **Pourquoi la collecte prend-elle 20 minutes ?** Le Guichet-Emplois demande 5 secondes entre deux pages dans son `robots.txt`, et il y a environ 110 pages de résultats. Les fiches déjà lues sont gardées en cache.
- **Que se passe-t-il si un site est en panne ?** Les autres sources continuent, et un avertissement le dit. Si aucune source ne répond, les offres de la collecte précédente sont gardées.
- **Qu'avez-vous repris des autres ?** Voir la diapositive 5 et le README : lecture RDFa (Hugo, Mamadou), liste de technologies (Hugo), cache (Gregory, Mamadou), modèle commun (Gregory).
