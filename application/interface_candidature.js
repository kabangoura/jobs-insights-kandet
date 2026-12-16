// Aide à la candidature pour l'offre choisie (projet final, lot 3) :
// analyse du CV pour cette offre, CV adapté, lettre proposée et fichier Word.
// Règle de base : rien n'est inventé. Le CV adapté contient exactement les mots du CV, seulement
// réordonnés ; la lettre ne dit du candidat que ce qui est dans son CV, et laisse des zones
// [entre crochets] pour le reste.

function creerAideCandidature(REGLES) {
  const simple = (t) => String(t || "").normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase();
  const technos = REGLES.technologies.map(([nom, src]) => [nom, new RegExp(src, "iu")]);
  const competences = REGLES.competences.map(([nom, src]) => [nom, new RegExp(src, "u")]);
  const langues = Object.entries(REGLES.langues).map(([nom, src]) => [nom, new RegExp(src, "u")]);
  const technosDe = (t) => technos.filter(([, re]) => re.test(t)).map(([nom]) => nom);
  const competencesDe = (t) => competences.filter(([, re]) => re.test(simple(t))).map(([nom]) => nom);

  // --- Sections du CV ----------------------------------------------------------------------
  // Titres reconnus (sans accents, sans « : » à la fin). Une ligne plus longue que 40 caractères
  // n'est jamais un titre.
  const TITRES = [
    ["profil", /^(profil( professionnel)?|objectif( professionnel| de carriere)?|sommaire|resume|a propos( de moi)?|presentation|profile|summary|objective|about me)$/],
    ["competences", /^(competences?( techniques| informatiques| cles| professionnelles)?|connaissances( techniques| informatiques)?|habiletes( techniques)?|aptitudes|outils|technologies|skills|technical skills|key skills)$/],
    ["formation", /^(formations?( academiques?| scolaires?)?|etudes|scolarite|diplomes?|education)$/],
    ["experience", /^(experiences?( professionnelles?| de travail| pertinentes?)?|emplois?|parcours professionnel|work experience|professional experience|employment)$/],
    ["projets", /^(projets?( personnels| academiques| scolaires| realises| informatiques)?|realisations|projects)$/],
    ["langues", /^(langues( parlees)?|languages)$/],
    ["autres", /^(certifications?|benevolat|implications?|interets|loisirs|references|disponibilites?|qualites|activites|volunteering|interests|availability|certificates)$/],
  ];
  const PUCE = /^\s*[•\-*–▪◦·]\s+/;
  const nettoyerTitre = (ligne) => simple(ligne).replace(/^[\s•\-*–▪◦·]+/, "").replace(/\s*:\s*$/, "").trim();

  function cleTitre(ligne) {
    const t = nettoyerTitre(ligne);
    if (!t || t.length > 40) return null;
    // « Langues et qualités personnelles », « Compétences & outils » : le premier mot donne la section.
    const debut = t.split(/\s+(?:et|and|&)\s+/)[0];
    for (const [cle, re] of TITRES) if (re.test(t) || re.test(debut)) return cle;
    return null;
  }

  // Titre et contenu sur la même ligne : « Langues : français, anglais ». Pas pour les compétences :
  // « Outils : Git, Docker » est une ligne de la section Compétences, pas une nouvelle section.
  function titreEnLigne(ligne) {
    const m = /^\s*([^:]{2,30}):\s*\S/.exec(ligne);
    if (!m) return null;
    const cle = cleTitre(m[1]);
    return cle && cle !== "competences" ? cle : null;
  }

  // « Outils : Git, Docker » suivi de « Méthodologies : Agile » : deux lignes, jamais recollées.
  const ETIQUETTE = /^\s*(?:[•\-*–▪◦·]\s+)?[^:]{2,40}\s?:\s*\S/;

  // Un PDF coupe les longues phrases en lignes. On recolle une ligne à la précédente quand celle-ci
  // est longue (au moins 75 % de la plus longue) et ne finit pas par une ponctuation de fin.
  function recoller(texte) {
    const lignes = String(texte || "").replace(/\r/g, "").split("\n").map((l) => l.trim());
    const max = Math.max(0, ...lignes.map((l) => l.length));
    const sortie = [];
    for (const ligne of lignes) {
      const avant = sortie[sortie.length - 1];
      const suite = avant && ligne && max >= 60 && avant.length >= 0.75 * max && !/[.;:!?)]$/.test(avant)
        && !PUCE.test(ligne) && !cleTitre(ligne) && !(ETIQUETTE.test(avant) && ETIQUETTE.test(ligne));
      if (suite) sortie[sortie.length - 1] = avant + " " + ligne;
      else sortie.push(ligne);
    }
    return sortie;
  }

  // Les lignes d'une section en « entrées ». Si la section mélange des lignes avec et sans puce,
  // une ligne sans puce (ex. « Développeur, Agence X, 2025 ») garde les puces qui la suivent.
  // Projets, expérience, formation : plusieurs lignes sans puce de suite (titre du projet, date,
  // « Technologies : … ») sont le début de la même entrée.
  function entrees(lignes, cle) {
    const avecPuce = lignes.filter((l) => PUCE.test(l)).length;
    if (!avecPuce || avecPuce === lignes.length) return lignes.map((l) => [l]);
    const enBloc = ["projets", "experience", "formation"].includes(cle);
    const groupes = [];
    let precedenteAvecPuce = true;
    for (const l of lignes) {
      const puce = PUCE.test(l);
      if (groupes.length && (puce || (enBloc && !precedenteAvecPuce))) groupes[groupes.length - 1].push(l);
      else groupes.push([l]);
      precedenteAvecPuce = puce;
    }
    return groupes;
  }

  function decouper(texte) {
    const entete = [], sections = [];
    let courante = null;
    for (const ligne of recoller(texte)) {
      if (!ligne) continue;
      const cle = cleTitre(ligne);
      // « • Langues : français » dans la section Langues reste une ligne de cette section.
      const enLigne = !cle && titreEnLigne(ligne);
      const memeSection = enLigne && courante && courante.cle === enLigne;
      if (cle) { courante = { cle, titre: ligne, lignes: [] }; sections.push(courante); }
      else if (enLigne && !memeSection) { sections.push({ cle: enLigne, titre: ligne, lignes: [] }); courante = null; }
      else if (courante) courante.lignes.push(ligne);
      else entete.push(ligne);
    }
    for (const s of sections) s.entrees = entrees(s.lignes, s.cle);
    return { entete, sections };
  }

  // --- CV adapté -------------------------------------------------------------------------------
  const ORDRE = ["profil", "competences", "projets-experience", "formation", "langues", "autres"];

  function adapterCv(texte, offre) {
    const cv = decouper(texte);
    if (cv.sections.length < 2) {
      return { ok: false, raison: "Les sections du CV (Compétences, Formation, Expérience…) n'ont pas été reconnues : le CV n'est pas réorganisé. Suivez plutôt les modifications proposées ci-dessus." };
    }
    const demandees = new Set([...offre.technos, ...offre.competences]);
    const trouvees = (t) => [...new Set([...technosDe(t), ...competencesDe(t)])].filter((n) => demandees.has(n));
    const changements = [];
    const triStable = (liste, cle) => liste.map((v, i) => [v, i]).sort((a, b) => cle(b[0]) - cle(a[0]) || a[1] - b[1]).map(([v]) => v);

    for (const s of cv.sections) {
      if (s.cle === "competences") {
        // Dans « Langages : Java, Python, SQL », les éléments demandés passent en premier.
        s.entrees = s.entrees.map((e) => e.map((ligne) => {
          const m = /^(\s*(?:[•\-*–▪◦·]\s+)?[^:]{1,40}:\s*)(.+?)(\.?)$/.exec(ligne);
          if (!m || m[2].includes("(")) return ligne;
          const elements = m[2].split(/\s*,\s*/);
          const tries = triStable(elements, (x) => (trouvees(x).length ? 1 : 0));
          return m[1] + tries.join(", ") + m[3];
        }));
      }
      if (["competences", "projets", "experience"].includes(s.cle)) {
        const avant = s.entrees.map((e) => e.join("\n"));
        s.entrees = triStable(s.entrees, (e) => trouvees(e.join(" ")).length);
        const premiere = s.entrees[0] ? s.entrees[0].join(" ") : "";
        if (s.entrees.length > 1 && s.entrees[0].join("\n") !== avant[0] && trouvees(premiere).length) {
          changements.push(`« ${raccourcir(premiere)} » passe en premier dans « ${s.titre.replace(/\s*:\s*$/, "")} » (${trouvees(premiere).join(", ")}).`);
        }
      }
    }
    const lignesCompetences = cv.sections.filter((s) => s.cle === "competences").flatMap((s) => s.entrees.flat());
    const misEnAvant = [...new Set(lignesCompetences.flatMap(trouvees))];
    if (misEnAvant.length) changements.unshift(`Dans les compétences, ce que l'offre demande est placé en premier : ${misEnAvant.join(", ")}.`);

    // Projets et expérience : la section la plus proche de l'offre passe avant l'autre.
    const poids = (s) => trouvees(s.entrees.flat().join(" ")).length;
    const pe = cv.sections.filter((s) => s.cle === "projets" || s.cle === "experience");
    const peTries = triStable(pe, poids);
    if (pe.length > 1 && peTries[0] !== pe[0]) {
      changements.push(`La section « ${peTries[0].titre.replace(/\s*:\s*$/, "")} » passe avant « ${pe[0].titre.replace(/\s*:\s*$/, "")} » : elle montre plus de ce que l'offre demande (${poids(peTries[0])} contre ${poids(pe[0])}).`);
    }
    const rang = (s) => ORDRE.indexOf(s.cle === "projets" || s.cle === "experience" ? "projets-experience" : s.cle);
    const autres = cv.sections.filter((s) => s.cle !== "projets" && s.cle !== "experience");
    const ordre = triStable([...autres, ...peTries].sort((a, b) => rang(a) - rang(b)), () => 0);
    // Garder l'ordre de pe trié à l'intérieur du groupe projets-expérience.
    const resultat = [];
    for (const cle of ORDRE) {
      if (cle === "projets-experience") resultat.push(...peTries);
      else resultat.push(...ordre.filter((s) => s.cle === cle));
    }
    const titresOrdreAvant = cv.sections.map((s) => s.titre).join("|");
    if (resultat.map((s) => s.titre).join("|") !== titresOrdreAvant && !changements.some((c) => c.startsWith("La section"))) {
      changements.push("Ordre des sections : profil, compétences, projets et expérience, formation, puis le reste.");
    }

    const lignes = [...cv.entete];
    const titres = [];
    for (const s of resultat) {
      lignes.push("");
      lignes.push(s.titre);
      titres.push(s.titre);
      for (const e of s.entrees) lignes.push(...e);
    }
    if (!changements.length) changements.push("Votre CV est déjà dans un bon ordre pour cette offre : rien n'a été déplacé.");
    return { ok: true, texte: lignes.join("\n").trim(), titres, changements };
  }

  const raccourcir = (t, n = 70) => (t.length > n ? t.slice(0, n - 1).trimEnd() + "…" : t).replace(PUCE, "");

  // --- Analyse du CV pour cette offre (mêmes phrases que suggestions() dans candidature.py) ---
  function languesDemandees(o) {
    const demandees = [];
    for (const valeur of o.langues) {
      const t = simple(valeur);
      if (t.includes("bilingue")) demandees.push("Français", "Anglais");
      for (const [nom, re] of langues) if (re.test(t)) demandees.push(nom);
    }
    return [...new Set(demandees)];
  }

  function analyser(p, r, o, aujourdhui = new Date()) {
    const communs = r ? r.communs : [], manquants = r ? r.manquants : o.technos;
    const competencesManquantes = o.competences.filter((c) => !p.competences.includes(c));
    const conseils = [];
    if (communs.length) {
      conseils.push("Mettez en avant " + communs.join(", ")
        + " : l'offre les demande et ils sont déjà dans votre CV. Placez-les en haut de vos compétences et montrez-les dans un projet.");
    }
    if (manquants.length) {
      const plusieurs = manquants.length > 1;
      conseils.push("L'offre mentionne aussi " + manquants.join(", ")
        + (plusieurs ? ". Ajoutez-les seulement si vous les connaissez vraiment" : ". Ajoutez-la seulement si vous la connaissez vraiment")
        + "; sinon, c'est un sujet à apprendre ou à aborder en entrevue.");
    }
    if (competencesManquantes.length) {
      conseils.push("Compétences recherchées absentes du CV : " + competencesManquantes.join(", ")
        + ". Si vous en avez l'expérience (cours, projet, emploi), décrivez-la avec un exemple.");
    }
    const languesManquantes = languesDemandees(o).filter((n) => !p.langues.includes(n));
    if (languesManquantes.length) conseils.push("Langue(s) demandée(s) par l'offre et absente(s) du CV : " + languesManquantes.join(", ") + ".");
    const besoin = o.experienceMin;
    if (besoin !== null && besoin !== undefined && (p.annees || 0) < besoin) {
      conseils.push(`L'offre demande ${o.experience || `${besoin} an(s)`} d'expérience. Mettez en valeur vos stages, projets d'équipe et emplois étudiants en TI, avec leur durée.`);
    }
    if (o.etudes && simple(o.etudes).includes("baccalaureat") && !p.baccalaureat) {
      conseils.push(`Études demandées : ${o.etudes}. Si vous n'avez pas ce diplôme, insistez sur l'« expérience équivalente » quand l'offre l'accepte.`);
    }
    if (o.taches.length) conseils.push("Reliez vos projets à ces tâches de l'offre : " + o.taches.slice(0, 3).join("; ") + ".");
    else if (o.resume) conseils.push(`Relisez le début de l'offre et reprenez ses mots-clés : « ${o.resume.slice(0, 200)} »`);
    if (!o.aDescription && o.lienOrigine) conseils.push(`La description complète est seulement sur le site d'origine : ${o.lienOrigine}`);
    if (p.chercheStage && !o.stage) conseils.push("Cette offre n'est pas présentée comme un stage : demandez à l'employeur s'il accepte les stagiaires.");
    if (o.expire) {
      const jour = new Date(aujourdhui); jour.setHours(0, 0, 0, 0);
      const jours = Math.round((new Date(o.expire + "T00:00:00") - jour) / 86400000);
      if (jours === 0) conseils.push(`Postulez vite : l'offre expire aujourd'hui (${o.expire}).`);
      else if (jours > 0 && jours <= 7) conseils.push(`Postulez vite : l'offre expire le ${o.expire} (dans ${jours} jour${jours > 1 ? "s" : ""}).`);
    }

    const forts = [];
    if (communs.length) forts.push("Technologies demandées et présentes dans votre CV : " + communs.join(", ") + ".");
    if (r && r.communsCompetences.length) forts.push("Compétences demandées et présentes dans votre CV : " + r.communsCompetences.join(", ") + ".");
    const languesCommunes = languesDemandees(o).filter((n) => p.langues.includes(n));
    if (languesCommunes.length) forts.push("Langue(s) demandée(s) et présente(s) dans votre CV : " + languesCommunes.join(", ") + ".");
    if (r && r.niveau === "accessible") forts.push(`Niveau de l'offre accessible pour votre profil (${p.niveau}).`);
    if (p.chercheStage && o.stage) forts.push("Vous cherchez un stage, et cette offre en est un.");

    const ameliorer = [];
    if (manquants.length) ameliorer.push("Technologies demandées, absentes du CV : " + manquants.join(", ") + ".");
    if (competencesManquantes.length) ameliorer.push("Compétences demandées, absentes du CV : " + competencesManquantes.join(", ") + ".");
    if (languesManquantes.length) ameliorer.push("Langue(s) demandée(s), absente(s) du CV : " + languesManquantes.join(", ") + ".");
    if (r && r.niveau !== "accessible" && r.niveau !== "non précisé") ameliorer.push(`Niveau de l'offre ${r.niveau} de votre profil (${p.niveau || "non précisé"}).`);
    if (besoin !== null && besoin !== undefined && (p.annees || 0) < besoin) ameliorer.push(`Expérience demandée : ${o.experience || besoin + " an(s)"}.`);
    return { forts, ameliorer, conseils };
  }

  // --- Lettre proposée -----------------------------------------------------------------------
  const liste = (noms, et) => (noms.length <= 1 ? noms.join("") : noms.slice(0, -1).join(", ") + ` ${et} ` + noms[noms.length - 1]);

  function lettre(texteCv, p, r, o, { anglais = false, aujourdhui = new Date() } = {}) {
    const cv = decouper(texteCv);
    const communs = r ? r.communs : [];
    const communsCompetences = r ? r.communsCompetences.slice(0, 3) : [];
    const demandees = new Set([...o.technos, ...o.competences]);
    // Exemples tirés du CV, cités tels quels : dans « Projets » et dans « Expérience », l'entrée la
    // plus proche de l'offre (au plus une par section, et seulement si elle touche à l'offre).
    const exemples = [];
    for (const cle of ["projets", "experience"]) {
      let exemple = "", meilleur = 0;
      for (const s of cv.sections.filter((x) => x.cle === cle)) {
        for (const e of s.entrees) {
          const t = e.map((l) => l.replace(PUCE, "").trim()).join(" ");
          const n = [...new Set([...technosDe(t), ...competencesDe(t)])].filter((x) => demandees.has(x)).length;
          if (n > meilleur) { meilleur = n; exemple = t; }
        }
      }
      if (exemple) exemples.push([meilleur, exemple]);
    }
    exemples.sort((a, b) => b[0] - a[0]);
    const cites = exemples.map(([, e]) => e);
    const dispo = cv.sections.filter((s) => /disponib|availab/.test(simple(s.titre))).flatMap((s) => [s.titre.includes(":") && !/:\s*$/.test(s.titre) ? s.titre : "", ...s.entrees.flat()]).filter(Boolean).map((l) => l.replace(PUCE, ""))[0] || "";
    const parlees = languesDemandees(o).length ? languesDemandees(o).filter((n) => p.langues.includes(n)) : p.langues;
    const employeur = o.employeur || (anglais ? "[Company name]" : "[Nom de l'employeur]");
    const date = new Intl.DateTimeFormat(anglais ? "en-CA" : "fr-CA", { day: "numeric", month: "long", year: "numeric" }).format(aujourdhui);

    if (anglais) {
      const nomsLangues = parlees.map((n) => ({ Français: "French", Anglais: "English" })[n] || n);
      return [
        "[Your full name]", "[Your email] · [Your phone number]", "", `[City], ${date}`, "", employeur, "",
        `Re: Application for the position of ${o.titre}`, "", "Dear Hiring Manager,", "",
        `I am applying for the ${o.titre} position at ${employeur}${o.ville ? ` in ${o.ville}` : ""}.`
          + (p.chercheStage && o.stage ? " I am looking for an internship, and this offer matches what I am looking for." : ""),
        "",
        [communs.length ? `Your posting asks for ${liste(communs, "and")}, which are part of my skills, as shown in my résumé.` : "",
          cites.length ? `${cites.length > 1 ? "Examples" : "An example"} from my résumé: ${cites.map((e) => `"${e}"`).join(" and ")}` : ""].filter(Boolean).join(" "),
        o.taches.length ? `\nYour posting also mentions this task: "${o.taches[0]}". [a concrete example of my experience]` : "",
        "", `[why this company interests me]`,
        nomsLangues.length ? `\nI speak ${liste(nomsLangues, "and")}.` : "",
        dispo ? `Availability: ${dispo}` : (p.chercheStage ? "[my availability dates]" : ""),
        "", "Thank you for considering my application. I would welcome the opportunity to discuss it with you.", "",
        "Sincerely,", "", "[Your full name]",
      ].filter((l, i, t) => !(l === "" && t[i - 1] === "")).join("\n").replace(/\n{3,}/g, "\n\n").trim();
    }
    const nomsLangues = parlees.map((n) => n.toLowerCase());
    return [
      "[Votre prénom et nom]", "[Votre courriel] · [Votre téléphone]", "", `[Ville], le ${date}`, "", employeur, "",
      `Objet : candidature au poste de ${o.titre}`, "", "Madame, Monsieur,", "",
      `Je vous présente ma candidature au poste de ${o.titre} chez ${employeur}${o.ville ? `, à ${o.ville}` : ""}.`
        + (p.chercheStage && o.stage ? " Je cherche un stage, et votre offre correspond à ce que je recherche." : ""),
      "",
      [communs.length ? `Votre offre demande notamment ${liste(communs, "et")}. Ces technologies font partie de mes compétences, comme le montre mon CV.` : "",
        communsCompetences.length ? `Mon profil touche aussi ${communsCompetences.length > 1 ? "aux domaines recherchés" : "au domaine recherché"} : ${liste(communsCompetences, "et")}.` : "",
        cites.length ? `Mon CV en donne ${cites.length > 1 ? "des exemples" : "un exemple"} : ${cites.map((e) => `« ${e} »`).join(" et ")}` : ""].filter(Boolean).join(" "),
      o.taches.length ? `\nVotre offre mentionne aussi cette tâche : « ${o.taches[0]} ». [exemple concret lié à cette tâche]` : "",
      "", "[pourquoi cet employeur vous intéresse]",
      nomsLangues.length ? `\nJe parle ${liste(nomsLangues, "et")}.` : "",
      dispo ? `Mes disponibilités : ${dispo}` : (p.chercheStage ? "[vos dates de disponibilité]" : ""),
      "", "Je vous remercie de l'attention portée à ma candidature et je reste disponible pour un entretien.", "",
      "Veuillez agréer, Madame, Monsieur, mes salutations distinguées.", "", "[Votre prénom et nom]",
    ].filter((l, i, t) => !(l === "" && t[i - 1] === "")).join("\n").replace(/\n{3,}/g, "\n\n").trim();
  }

  return { decouper, adapterCv, analyser, lettre, recoller };
}

// --- Fichier Word (.docx) fabriqué dans la page, sans bibliothèque --------------------------
// Un .docx est une archive ZIP de trois fichiers XML. Ici, archive « stockée » (non compressée),
// ce que Word accepte. Un paragraphe par ligne ; les lignes de `titres` sont en gras.
function fichierDocx(texte, titres = []) {
  const enGras = new Set(titres);
  // Les caractères de contrôle (parfois copiés d'un PDF) sont interdits en XML : Word refuserait le fichier.
  const echapper = (t) => t.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").replace(/&/g, "&amp;").replace(/[<]/g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  const W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main";
  const paragraphes = String(texte).split("\n").map((ligne) => {
    const gras = enGras.has(ligne) ? "<w:rPr><w:b/></w:rPr>" : "";
    return `<w:p><w:r>${gras}<w:t xml:space="preserve">${echapper(ligne)}</w:t></w:r></w:p>`;
  }).join("");
  const fichiers = [
    ["[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'],
    ["_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'],
    ["word/document.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="${W}"><w:body>${paragraphes}<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="0" w:footer="0" w:gutter="0"/></w:sectPr></w:body></w:document>`],
  ];
  const encodeur = new TextEncoder();
  const table = new Uint32Array(256).map((_, n) => { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
  const crc32 = (octets) => { let c = 0xffffffff; for (const b of octets) c = table[(c ^ b) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
  const morceaux = [], central = [];
  let position = 0;
  for (const [nom, contenu] of fichiers) {
    const n = encodeur.encode(nom), d = encodeur.encode(contenu), crc = crc32(d);
    const local = new DataView(new ArrayBuffer(30));
    [[0, 0x04034b50, 4], [4, 20, 2], [6, 0x0800, 2], [8, 0, 2], [10, 0, 2], [12, 0x21, 2], [14, crc, 4], [18, d.length, 4], [22, d.length, 4], [26, n.length, 2], [28, 0, 2]]
      .forEach(([o, v, t]) => (t === 4 ? local.setUint32(o, v, true) : local.setUint16(o, v, true)));
    const entree = new DataView(new ArrayBuffer(46));
    [[0, 0x02014b50, 4], [4, 20, 2], [6, 20, 2], [8, 0x0800, 2], [10, 0, 2], [12, 0, 2], [14, 0x21, 2], [16, crc, 4], [20, d.length, 4], [24, d.length, 4], [28, n.length, 2], [30, 0, 2], [32, 0, 2], [34, 0, 2], [36, 0, 2], [38, 0, 4], [42, position, 4]]
      .forEach(([o, v, t]) => (t === 4 ? entree.setUint32(o, v, true) : entree.setUint16(o, v, true)));
    morceaux.push(new Uint8Array(local.buffer), n, d);
    central.push(new Uint8Array(entree.buffer), n);
    position += 30 + n.length + d.length;
  }
  const tailleCentral = central.reduce((s, m) => s + m.length, 0);
  const fin = new DataView(new ArrayBuffer(22));
  [[0, 0x06054b50, 4], [4, 0, 2], [6, 0, 2], [8, fichiers.length, 2], [10, fichiers.length, 2], [12, tailleCentral, 4], [16, position, 4], [20, 0, 2]]
    .forEach(([o, v, t]) => (t === 4 ? fin.setUint32(o, v, true) : fin.setUint16(o, v, true)));
  const tout = [...morceaux, ...central, new Uint8Array(fin.buffer)];
  const sortie = new Uint8Array(tout.reduce((s, m) => s + m.length, 0));
  let i = 0;
  for (const m of tout) { sortie.set(m, i); i += m.length; }
  return sortie;
}

if (typeof module !== "undefined") module.exports = { creerAideCandidature, fichierDocx };
