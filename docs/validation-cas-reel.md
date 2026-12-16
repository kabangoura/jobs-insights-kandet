# Validation avec mon cas réel (lot 5)

Le 15 décembre 2026, j'ai fait le parcours complet demandé par les consignes (section 8) avec mon CV et ma lettre de présentation, sur une collecte faite le jour même.

**Confidentialité.** Le CV (PDF de 2 pages) et la lettre (PDF d'une page) restent dans `personnel/`, un dossier exclu de Git. Ce bilan ne reprend ni mes coordonnées ni le texte de mon CV. Il garde seulement ce que l'application en a compris (technologies, niveau…) et les résultats.

**Comment.** Les résultats viennent des mêmes fonctions que la page (`interface_cv.js` pour le profil et le classement, `interface_candidature.js` pour l'aide à la candidature) et de la lecture PDF du serveur (`candidature.read_cv`). Pour garder des traces exactes, je les ai lancées avec un petit script qui enregistre tout dans `personnel/validation/` (hors Git). Le même parcours se fait dans la page ; c'est celui de la démonstration.

## 1. Offres réellement collectées

Collecte du 15 décembre 2026 à 20 h 29 (bouton « Mettre à jour », même commande que `python main.py --nouveautes`) :

| Source | Annonces |
|---|---|
| Guichet-Emplois | 2 038, dont 1 923 d'un seul annonceur de masse |
| Greenhouse | 111 |
| Jobicy | 46 |
| Lever | 27 |
| Remotive | 3 |
| **Total** | **2 225 annonces ; 302 sans l'annonceur de masse** |

Aucune source en erreur. Depuis la collecte précédente (14 décembre) : 484 nouvelles offres et 510 disparues.

## 2. Recherche et filtres selon mes objectifs

Mon objectif : un **stage ou un premier poste en développement**, à **Québec ou en télétravail**.

Ce que donnent les filtres de la page (sur les 302 offres sans l'annonceur de masse) :

| Filtre | Offres |
|---|---|
| Région Capitale-Nationale | 17 |
| Mode de travail « Télétravail » | 77 |
| Capitale-Nationale ou télétravail, avec Python ou JavaScript | 39 |
| Capitale-Nationale ou télétravail, niveau débutant | 7 |
| Stages | 1 (AlayaCare, à Montréal) |

Constat : il y a très peu de stages publiés en décembre (un seul, pour l'été 2027) et seulement 28 offres de niveau débutant sur 302. Pour un étudiant, le filtre « Niveau » est plus utile que le filtre « Stages ».

## 3. Analyse du CV et pertinence du classement

### Profil détecté

| Élément | Résultat | Juste ? |
|---|---|---|
| Technologies (17) | Python, Java, JavaScript, TypeScript, C#, PHP, HTML/CSS, React, Node.js, SQL, PostgreSQL, MySQL, Oracle, Docker, Git, Linux, API REST | Oui, toutes sont dans le CV |
| Pas reconnues | Express, Bootstrap, Tailwind CSS, SQLite, JSON, Postman, Visual Studio Code, IntelliJ IDEA, modélisation MCD/MLD | Absentes de nos listes : limite connue |
| Compétences | Bases de données, Développement Web, Assurance qualité (« tests unitaires »), Agile / Scrum | Oui |
| Expérience | 0 an, niveau débutant | Oui : mon seul emploi est un emploi d'été hors TI |
| Langues | Français, anglais | Oui |
| Cherche un stage | Oui (« Recherche de stage / poste junior ») | Oui |

**Défaut trouvé dans mon CV, pas dans l'application.** Ma première version contenait encore des zones du modèle, comme « [Titre du poste, ex. : … / Support technique] ». L'application y a trouvé la compétence « Soutien aux utilisateurs », que je n'ai pas. Une fois les zones remplies, cette compétence a disparu. La règle lit des mots, sans comprendre qu'il s'agit d'un exemple. C'est aussi un bon rappel : il faut relire le profil détecté.

### Classement (15 premières offres)

261 offres sur 302 ont été comparées ; les 41 autres ne listent ni technologie ni compétence.

| # | Note | Poste (employeur) | Mon avis |
|---|---|---|---|
| 1 | 95 | Développeur Web full-stack (Les technologies Duologiq, Brossard) | Pertinent : débutant, mes technologies. Loin de Québec. |
| 2 | 94 | Développeur d'application Web (Media Graph Depot) | Pertinent : 1 an d'expérience demandé. |
| 3 | 86 | Analyste de données (Efficience Ti, Québec) | Moyen : baccalauréat demandé. |
| 4 | 85 | Développeur de logiciels (Nuglif) | Non : 2 ans d'expérience. |
| 5 | 83 | Analyste en intégration des systèmes (Solutions Metrix) | Moyen. |
| 6 | 80 | Senior Software Engineer (Mural, Jobicy) | **Non : poste senior.** |
| 7 | 78 | Consultant en systèmes informatiques (Scalian) | Non : 3 ans. |
| 8 | 77 | **Intern - Fullstack Developer, été 2027 (AlayaCare)** | **Le plus pertinent : c'est un stage.** |
| 9 | 77 | Développeur Web (Richard et Levesque, Saint-Augustin) | Non : 2 ans, mais près de Québec. |
| 10 | 76 | Documentation Platform Engineer (Tailscale) | Non. |
| 11 | 75 | Développeur de logiciels (Media Graph Depot) | Pertinent. |
| 12 | 72 | Développeur de sites Web (Technucom) | Non : 3 ans. |
| 13 | 71 | GTM Engineer (Tailscale) | Non. |
| 14 | 69 | Développeur.euse Java (Levio) | Non : 7 ans d'expérience. |
| 15 | 69 | Senior Java Engineer (Levio) | **Non : poste senior.** |

Bilan : **4 offres vraiment pertinentes et 2 moyennes sur 15.** Les technologies en commun sont justes à chaque ligne. Mais la note mesure surtout ces technologies : elle ne baisse pas assez pour un poste senior ou pour plusieurs années d'expérience, et le seul stage n'arrive que 8e. L'expérience demandée apparaît bien dans les conseils de chaque offre, mais pas dans la note. En pratique, j'ai obtenu un bien meilleur résultat en ajoutant le filtre « Niveau : débutant » ou « Stages ».

**Défaut trouvé et corrigé : dates limites périmées.** 8 des 15 offres avaient une date limite déjà passée (entre le 23 novembre et le 10 décembre). La page les marquait donc « Expirée » et **les retirait de « Offres pour moi »**, y compris les deux premières. Pourtant, elles étaient encore dans les résultats du jour. J'ai vérifié une fiche sur le site : la date limite dans notre cache était le 1er décembre, alors que le site affichait le 25 décembre. L'employeur avait repoussé la date, et le cache gardait l'ancienne fiche. Correction : une fiche en cache dont la date est passée est relue une fois (3 tests ajoutés dans `test_fiches.py`). Sur cette collecte, 44 offres du Guichet-Emplois sur 115 avaient une date passée dans le cache. Après relecture sur le site, **42 avaient une date repoussée** (maintenant entre le 16 et le 29 décembre). Les 2 autres n'ont pas répondu et gardent leur ancienne fiche. Après la correction, les 15 offres du tableau sont toutes ouvertes, et « Offres pour moi » les montre dans cet ordre.

## 4. Offre réelle choisie

**Intern - Fullstack Developer (Python - Summer 2027), AlayaCare, Montréal**, publiée le 11 décembre 2026 sur la page carrières d'AlayaCare (source Greenhouse). Annonce en anglais.

Pourquoi elle : c'est le seul stage de la collecte, il correspond à ma recherche, et l'offre demande Python, JavaScript, TypeScript, Docker, Git et des API REST, que j'ai dans mon CV.

## 5. Amélioration du CV et de la lettre

### Analyse pour cette offre

- **Points forts :** Python, JavaScript, TypeScript, Docker, Git et API REST demandés et présents dans le CV ; niveau débutant accessible ; c'est un stage, comme je le cherche.
- **À améliorer :** Vue.js et CI/CD demandés, absents du CV ; compétence « Infonuagique » absente.
- **Conseils :** mettre ces six technologies en haut des compétences ; n'ajouter Vue.js et CI/CD que si je les connais vraiment (sinon, en parler en entrevue).

Les conseils ne poussent jamais à ajouter une compétence absente du CV.

### CV adapté

**Premier essai : mauvais résultat.** Avec mon vrai CV en PDF, le CV adapté était mal découpé :

1. « PROFIL PROFESSIONNEL » n'était pas reconnu comme un titre (seul « Profil » l'était), donc la ligne de coordonnées et le profil étaient collés ensemble.
2. « LANGUES ET QUALITÉS PERSONNELLES » n'était pas reconnu non plus, à cause de « et qualités… ». La ligne « Savoir-être » se retrouvait en haut du CV.
3. Un projet écrit sur plusieurs lignes sans puce (titre, date, « Technologies : … ») était coupé en morceaux, puis ces morceaux étaient triés séparément.
4. Deux lignes « Outils : … » et « Méthodologies : … » étaient recollées en une seule.

Aucun mot n'était ajouté ni perdu, mais le CV n'était pas utilisable. J'ai corrigé les quatre règles dans `interface_candidature.js`, puis ajouté un test qui reprend cette mise en page avec un texte fictif (`test_adapted_cv_from_a_real_pdf_layout`). Ce test échoue avec l'ancien code.

**Après correction :**
- Dans les compétences, ce que l'offre demande passe en premier : Python, JavaScript, TypeScript, Docker, Git, API REST.
- Le projet « Application web de gestion de tâches » (Python, JavaScript, Git) passe avant l'autre projet.
- L'ordre des sections devient : profil, compétences, projets et expérience, formation, puis langues et qualités.

**Rien n'est inventé :** le CV adapté contient exactement les mêmes mots que mon CV, le même nombre de fois (comparaison automatique). Les fichiers Word produits par la page s'ouvrent sans erreur.

### Lettre proposée

L'annonce étant en anglais, la page propose une lettre en anglais :
- Elle cite le poste, l'employeur et la ville.
- Elle ne nomme que les technologies qui sont à la fois dans l'offre et dans mon CV.
- Elle reprend un passage de mon CV comme exemple de projet.
- Ce qu'elle ne peut pas savoir reste entre crochets : nom (deux fois), courriel, téléphone, ville, pourquoi cette entreprise, disponibilités.

Deux limites :
- le passage cité reste en français dans une lettre en anglais ;
- il réunit deux lignes du projet (technologies et première tâche) en une seule phrase.

### Vérification de ma propre lettre

| | Avant | Après |
|---|---|---|
| Zones à compléter (`[…]`) | 12 | 0 |
| Employeur cité | Non | Oui |
| Poste cité | Non | Oui |
| Technologies de l'offre citées | Python, JavaScript, Git | Python, JavaScript, Git |
| Absentes de la lettre, mais dans mon CV | TypeScript, Docker, API REST | TypeScript, Docker, API REST |

La vérification a bien repéré toutes les zones laissées vides du modèle, ce qui est le plus utile avant un envoi. Après les avoir remplies (entreprise, poste, ville, date), il reste un conseil juste : citer aussi TypeScript, Docker et les API REST. En revanche, les « mots-clés manquants » ne servent à rien ici (« about », « company », « healthcare »…). Ils viennent du début de l'annonce, qui présente l'entreprise en anglais, alors que ma lettre est en français.

## 6. Exactitude et limites

**Vérifié :**
- Technologies détectées dans le CV : toutes justes.
- Technologies en commun avec chaque offre : justes sur les 15 premières.
- CV adapté : mêmes mots que le CV.
- Lettre : ne cite que des technologies présentes dans le CV.
- La page et Python donnent le même classement : mêmes notes et même ordre que `python main.py --cv` sur les 15 premières offres.

**Corrigé grâce à ce cas réel :**
- découpage du CV adapté (4 règles) ;
- dates limites périmées dans le cache des fiches.

**Limites qui restent :**
- La note ne tient presque pas compte du niveau ni de l'expérience demandée : des postes seniors sont dans les 15 premiers. Il faut utiliser le filtre « Niveau ».
- Plusieurs outils de mon CV ne sont pas reconnus (Express, Bootstrap, SQLite, Postman…), car ils ne sont pas dans nos listes.
- Les règles lisent des mots, sans comprendre le contexte (la zone « Support technique » du modèle comptait comme une compétence).
- Dans une lettre en anglais, les passages cités du CV restent en français.
- Les mots-clés « manquants » de la lettre peuvent venir de la présentation de l'entreprise, pas du poste.
- Peu de stages sont publiés en décembre : le cas réel en a trouvé un seul.
