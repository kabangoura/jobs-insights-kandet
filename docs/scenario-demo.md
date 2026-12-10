# Scénario de la présentation et de la démonstration

Présentation du mercredi 16 décembre 2026. Diapositives : [`presentation-projet-final.pptx`](presentation-projet-final.pptx). Les notes de présentation sont sous chaque diapositive.

Durée visée : environ 12 minutes, plus les questions. La démonstration est au centre, comme le demandent les consignes.

| Temps | Diapositives | Contenu |
|---|---|---|
| 0:00 | 1 à 3 | La solution : objectifs, approche, parcours en 5 étapes |
| 2:00 | 4 et 5 | Architecture et ce que je reprends de la classe |
| 4:00 | 6 et 7 | Collecte et traitement |
| 5:30 | 8 | **Démonstration** : offres, filtres, fiche, CV, classement |
| 9:00 | 9 | **Démonstration** : aide à la candidature |
| 11:00 | 10 et 11 | Bilan, puis questions |

## À préparer la veille (15 décembre)

1. Lancer une collecte complète avec le bouton « Mettre à jour les offres » (environ 20 minutes), pour avoir des offres récentes. Vérifier qu'elle finit sans erreur.
2. Lancer les tests : `cd application`, puis `python -m unittest discover -p "test_*.py"`.
3. Préparer une version **expurgée** de mon CV dans `personnel/` (sans adresse, téléphone ni courriel), en PDF et en Word.
4. Choisir à l'avance **l'offre réelle** de la démonstration : une offre récente, non expirée, qui demande des technologies de mon CV. Noter son titre pour la retrouver vite avec la recherche.
5. Préparer ma lettre de présentation (version expurgée), pour montrer la vérification d'une lettre existante.
6. Le matin : ouvrir `Demarrer.cmd`, vérifier que la page s'affiche, fermer les autres fenêtres et agrandir le texte du navigateur (Ctrl et +) pour qu'on lise bien au projecteur.

## Déroulement de la démonstration

**Partie 4 : exploration, recherche et classement** (environ 3 min 30 s)

1. La page est déjà ouverte (`Demarrer.cmd`). Montrer l'en-tête : le nombre d'offres, la date de la collecte et les nouveautés.
2. Montrer le bouton **« Mettre à jour les offres »** et expliquer : il relance les cinq collecteurs, la progression s'affiche dans la page, et une collecte complète prend environ 20 minutes. Ne pas la lancer en direct.
3. Filtres : choisir la région Capitale-Nationale, puis une technologie (par exemple Python), puis cocher « Stages seulement ». Montrer que le nombre d'offres change et que l'adresse garde la recherche.
4. Ouvrir la **fiche détaillée** d'une offre : description, études, expérience, langues, lien vers l'annonce d'origine.
5. Étape **Mon profil** : déposer mon CV en PDF, puis cliquer sur « Analyser mon CV ». Lire ce que la page a compris : technologies, compétences, langues, recherche de stage.
6. Étape **Offres pour moi** : les offres classées, avec la note sur 100. Ouvrir « Comment la note sur 100 est calculée ». Montrer, pour une offre, les technologies en commun et celles qui manquent.

**Partie 5 : aide à la candidature** (environ 2 min)

1. Sur l'offre choisie la veille, cliquer sur **« Préparer ma candidature »**.
2. **Mon CV et cette offre** : lire un point fort et une modification proposée.
3. **CV adapté** : montrer la liste des changements, puis le texte. Insister : ce sont exactement les mots de mon CV, dans un autre ordre.
4. **Lettre proposée** : montrer la phrase citée de mon CV et les passages [entre crochets]. Cliquer sur « Vérifier cette lettre » : le vérificateur signale les zones à compléter.
5. Cliquer sur **« Télécharger en Word (.docx) »** et ouvrir le fichier dans Word.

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
