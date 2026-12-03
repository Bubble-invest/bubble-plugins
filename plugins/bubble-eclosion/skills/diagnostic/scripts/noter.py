#!/usr/bin/env python3
"""Calculs de la grille Bubble et de la matrice des risques (bibliothèque standard seulement).

Le programme fait l'arithmétique (totaux, note, case de la matrice). Le jugement reste à Claude :
un score sans preuve écrite n'est jamais compté, il devient « non évalué ».

Usage :
  noter.py notes fichier.json      totaux et note à partir des critères (fichier.json peut être « - » : entrée standard)
  noter.py cellule P I             case de la matrice (probabilité P, impact I, de 1 à 3)
  noter.py matrice fichier.json    cases avant / après l'IA, par processus (« - » : entrée standard)
  noter.py sources DOSSIER [SECTEUR] [--relecture]  points actifs des sources validées du registre (lecture seule)
  noter.py matrice-cca fichier.json  total par domaine du guide (F1-F5, P1-P7), jamais dans « notes » (« - » : entrée standard)
  noter.py releve DOSSIER [--racine RACINE]  comptes sur un dossier de skills (lecture seule, aucun contenu recopié);
                                   avec --racine : + mesures du projet (releve_projet.py)
  noter.py pratiques -             points « code » notés par le programme, total, tri, étape de maturité
  noter.py controle -              contrôle du brouillon d'audit avant de l'écrire (entrée standard : le texte, ou
                                   {"brouillon": texte, "noms_connus": [...]} pour refuser aussi les noms lus chez le client)
"""
import hashlib
import json
import os
import re
import sys

AXES = ["fiabilite_chiffres", "garde_fous_humains", "donnees", "robustesse_tests", "maintenance"]
MIN_PREUVE = 8  # caractères : une preuve écrite, pas un mot
BANDES = [(80, "A"), (60, "B"), (40, "C"), (0, "D")]
NON_EVALUE = "non évalué"


def _entier(v, bas, haut, nom):
    if isinstance(v, bool) or not isinstance(v, int) or not bas <= v <= haut:
        raise ValueError(f"{nom} doit être un nombre entier de {bas} à {haut}")
    return v


def calculer_notes(donnees):
    if not isinstance(donnees, dict) or not isinstance(donnees.get("criteres"), list):
        raise ValueError("le fichier doit contenir une liste « criteres »")
    vus = {}
    for c in donnees["criteres"]:
        axe = c.get("axe") if isinstance(c, dict) else None
        if axe not in AXES:
            raise ValueError(f"axe inconnu : {axe!r}")
        if axe in vus:
            raise ValueError(f"axe en double : {axe}")
        vus[axe] = c
    axes, total, maximum, evalues = [], 0, 0, 0
    for axe in AXES:
        c = vus.get(axe)
        score, preuve = (c.get("score"), (c.get("preuve") or "")) if c else (None, "")
        preuve = preuve.strip() if isinstance(preuve, str) else ""
        if score is not None:
            _entier(score, 0, 3, f"score de {axe}")
        if score is None or len(preuve) < MIN_PREUVE:
            ligne = {"axe": axe, "score": None, "statut": NON_EVALUE, "preuve": preuve}
            if score is not None:
                ligne["avertissement"] = "score donné sans preuve écrite : non compté"
        else:
            ligne = {"axe": axe, "score": score, "statut": "noté", "preuve": preuve}
            total += score
            maximum += 3
            evalues += 1
        axes.append(ligne)
    non_evalues = len(AXES) - evalues
    if evalues == 0:
        note, pourcentage = "non noté", None
    else:
        pourcentage = round(100 * total / maximum)
        note = next(l for seuil, l in BANDES if pourcentage >= seuil)
    base = f"Note fondée sur {evalues} critères sur {len(AXES)}"
    if non_evalues:
        base += f" ({non_evalues} non évalué{'s' if non_evalues > 1 else ''})"
    base += ". Total des critères évalués, rapporté à leur maximum : A à partir de 80 %, B de 60 %, C de 40 %, D en dessous."
    return {"axes": axes, "total": total, "maximum": maximum, "evalues": evalues, "non_evalues": non_evalues,
            "pourcentage": pourcentage, "note": note, "base": base}


def cellule(probabilite, impact):
    p = _entier(probabilite, 1, 3, "la probabilité")
    i = _entier(impact, 1, 3, "l'impact")
    v = p * i
    niveau = "faible" if v <= 2 else "moyen" if v <= 4 else "élevé"
    return {"probabilite": p, "impact": i, "valeur": v, "niveau": niveau}


def _cote(bloc):
    if not isinstance(bloc, dict) or "probabilite" not in bloc or "impact" not in bloc:
        return None
    return cellule(bloc["probabilite"], bloc["impact"])


def calculer_matrice(donnees):
    if not isinstance(donnees, dict) or not isinstance(donnees.get("processus"), list):
        raise ValueError("le fichier doit contenir une liste « processus »")
    sortie = []
    for p in donnees["processus"]:
        avant, apres = _cote(p.get("avant")), _cote(p.get("apres"))
        if avant is None or apres is None:
            variation = NON_EVALUE
        else:
            variation = "baisse" if apres["valeur"] < avant["valeur"] else "hausse" if apres["valeur"] > avant["valeur"] else "stable"
        sortie.append({"nom": p.get("nom", ""), "avant": avant or NON_EVALUE, "apres": apres or NON_EVALUE,
                       "variation": variation})
    return {"processus": sortie}


# --- Pratiques du guide (bubble-audit 0.2.0) ---------------------------------------------------------------
# Le programme lit le registre, compte et additionne. Le jugement (points « jugement », applicabilité) reste à
# Claude ; un point « code » est noté ici, à partir d'un compte, jamais à partir d'un score donné à la main.

TYPES_PREUVE = ["skills", "registre", "traces", "document", "declaration"]
ETATS = ("noté", NON_EVALUE, "déclaré, non vérifié", "non applicable")
INTERDIT_PREUVE = [
    (re.compile(r"\d[\d\s.,]*\s?(€|k€|m€|\$|euros?\b|eur\b|usd\b)", re.I), "montant"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "adresse électronique"),
    (re.compile(r"(\+33|\b0)[1-9](?:[\s.-]?\d{2}){4}\b"), "numéro de téléphone"),
    (re.compile(r"[\w-]+\.(pdf|docx?|xlsx?|csv|pptx?|msg|eml|jpe?g|png|zip)\b", re.I), "nom de fichier"),
]
# Civilité suivie d'un nom. Les prénoms seuls ne sont pas devinés ici : les noms réellement lus chez le client
# arrivent par « noms_connus » et sont refusés mot pour mot. Limites dites dans le rapport et dans GARDE-FOUS.md : un nom
# seul, sans civilité, jamais relevé dans les fichiers du cabinet, et un nom écrit en minuscules après une fonction
# (« la gérante dupont ») ne sont pas vérifiables par programme.
CIV_ABREGEES = {"m", "me", "dr", "pr", "mr", "mrs", "ms"}
CIV_PLEINES = {"monsieur", "messieurs", "madame", "mesdames", "mademoiselle", "mesdemoiselles", "maître", "maîtres",
               "maitre", "maitres", "docteur", "docteurs", "professeur", "professeurs", "mme", "mmes", "mlle", "mlles"}
CIVILITE = re.compile(r"(?<![\w&-])(" + "|".join(sorted(CIV_ABREGEES | CIV_PLEINES, key=len, reverse=True))
                      + r")(\.?)(?![\w&-])", re.I)
MOTS_FONCTION = {"le", "la", "les", "et", "ou"}  # seuls mots en minuscules permis juste après une civilité pleine
# Les deux limites, mot pour mot (rapport, GARDE-FOUS.md et plan de la règle, comparés par un test).
LIMITES_NOMS = ("un nom seul, jamais relevé dans vos fichiers",
                "un nom écrit en minuscules après une fonction (« la gérante dupont »)")


def _espaces(texte):
    """Toute espace typographique (catégorie Zs : insécable, fine…) devient une espace simple avant le contrôle."""
    import unicodedata
    return "".join(" " if unicodedata.category(c) == "Zs" else c for c in str(texte))


def _civilite_nom(texte):
    """Vrai si une civilité est suivie d'un nom (règle sur les noms) :
    - un mot à majuscule, quel qu'il soit, entre la civilité et le prochain signe de ponctuation (. , ; : ! ? ) ou la
      fin de ligne, quels que soient les mots entre les deux (« Madame la directrice générale Lefort ») ;
    - un mot en minuscules juste après une civilité en toutes lettres (« monsieur garnier »), sauf le, la, les, et, ou, l'.
    Restent permis, parce que rien à majuscule ne suit : « M. le directeur », « Monsieur, », « Mme » seule,
    « Madame la présidente. », « M&A ». Une autre civilité qui suit (« Mesdames et Messieurs ») est jugée à son tour."""
    texte = _espaces(texte)
    for m in CIVILITE.finditer(texte):
        civ = m.group(1).lower()
        fenetre = re.split(r"[.,;:!?)\n]", texte[m.end():], maxsplit=1)[0]
        if fenetre and not fenetre[0].isspace():
            continue  # « M&A », « Mme| » : rien ne suit la civilité
        mots = re.findall(r"[^\W\d_][\w'’-]*", fenetre)
        for n, mot in enumerate(mots):
            bas = mot.lower()
            if bas in CIV_ABREGEES or bas in CIV_PLEINES:
                continue
            if mot[0].isupper():
                return True
            if n == 0 and civ in CIV_PLEINES and bas not in MOTS_FONCTION and not bas.startswith(("l'", "l’")):
                return True
    return False


def _motifs_noms(noms):
    """Chaque mot d'au moins 3 lettres des noms lus chez le client, cherché comme mot entier, sans casse."""
    mots = sorted({m for n in noms if isinstance(n, str) for m in re.findall(r"[^\W\d_][\w'-]{2,}", n)})
    return [re.compile(rf"(?<![\w-]){re.escape(m)}(?![\w-])", re.I) for m in mots]


def _nom_connu(texte, motifs):
    return any(m.search(texte) for m in motifs)


CHAMPS_POINT = ["id", "pratique", "preuves", "notation", "partage", "axe", "niveau", "prealable", "piste", "applicabilite",
                "verifie_le"]


def _json_fichier(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise ValueError(f"fichier illisible : {os.path.basename(chemin)} ({e.__class__.__name__})")


def _tags(applicabilite):
    if isinstance(applicabilite, str):
        return [applicabilite]
    if isinstance(applicabilite, list):
        return [t for t in applicabilite if isinstance(t, str)]
    if isinstance(applicabilite, dict):
        return [t for t in applicabilite.get("tags") or [] if isinstance(t, str)]
    return []


def _pages(point):
    src = point.get("source") if isinstance(point.get("source"), dict) else {}
    pages = src.get("pages") or point.get("pages") or []
    return [p for p in pages if isinstance(p, int)]


class FichierRefuse(ValueError):
    """A registry `fichier` that cannot be used: refuse, never skip."""


def resolve_fichier(registry_path, fichier):
    """Same rules as scripts/plugins/pratiques_paths.py resolve_fichier (pinned by a test): a plain .json file name,
    no folder, no « .. », present next to the registry. Anything else raises FichierRefuse."""
    if not isinstance(fichier, str) or not fichier.strip():
        raise FichierRefuse("« fichier » absent ou vide")
    if "/" in fichier or "\\" in fichier or ".." in fichier or fichier.startswith(".") or fichier != fichier.strip():
        raise FichierRefuse(f"« fichier » doit être un simple nom de fichier, sans dossier ni « .. » : {fichier!r}")
    if not fichier.endswith(".json"):
        raise FichierRefuse(f"« fichier » doit être un fichier .json : {fichier!r}")
    path = os.path.join(os.path.dirname(str(registry_path)), fichier)
    if not os.path.isfile(path):
        raise FichierRefuse(f"fichier de points absent à côté du registre : {fichier}")
    return path


def _points_matrice(dossier, e, sid, refusees):
    """Internal sectors only (matrice-cca): the points of the source's `fichier_matrice` (domaine, no client axis).
    Never read for a client sector. A refused or altered file is reported in `refusees`, never skipped silently."""
    try:
        chemin = resolve_fichier(os.path.join(dossier, "registre.json"), e.get("fichier_matrice"))
        with open(chemin, "rb") as f:
            brut = f.read()
        contenu = json.loads(brut.decode("utf-8"))
    except FichierRefuse as err:
        refusees.append({"id": sid, "raison": f"fichier matrice : {err}"})
        return []
    except (OSError, ValueError):
        refusees.append({"id": sid, "raison": "fichier matrice illisible"})
        return []
    attendu = e.get("matrice_sha256")
    if attendu and hashlib.sha256(brut).hexdigest() != attendu:
        refusees.append({"id": sid, "raison": "fichier matrice modifié depuis sa relecture (empreinte)"})
        return []
    liste = contenu.get("points") if isinstance(contenu, dict) else contenu
    return [p for p in liste or [] if isinstance(p, dict)]


def charger_sources(dossier, secteur=None, relecture=False):
    """Points actifs et notables des sources validées du registre pour un secteur. Rien n'est écrit.

    Seules les sources au statut « actif » sont prises ; `relecture` ajoute les sources « en_relecture », pour un
    essai interne chez Bubble seulement. Sans secteur : seulement les points « tous ». Une empreinte qui ne
    correspond plus au registre fait refuser la source (la copie livrée porte l'empreinte du fichier livré)."""
    reg = _json_fichier(os.path.join(dossier, "registre.json"))
    entrees = reg.get("sources") if isinstance(reg, dict) else reg
    if not isinstance(entrees, list):
        raise ValueError("le registre doit contenir une liste « sources »")
    secteur = (secteur or "").strip().lower() or None
    connus = sorted({t for e in entrees if isinstance(e, dict) for t in e.get("secteurs") or [] if t != "tous"})
    sources, refusees, points, lus = [], [], [], 0
    exclus = {"repere": 0, "hors_grille": 0, "extrait": 0, "hors_secteur": 0}
    interne = secteur in {str(s).lower() for s in (reg.get("secteurs_internes") or [] if isinstance(reg, dict) else [])}
    detail = []  # secteur interne seulement : chaque point écarté, avec sa raison et ses tags (aucun écart silencieux)

    def ecarte(p, raison):
        exclus[raison] += 1
        if interne:
            detail.append({"id": p.get("id"), "raison": raison, "tags": _tags(p.get("applicabilite"))})
    for e in entrees:
        admis = ("actif", "en_relecture") if relecture else ("actif",)
        if not isinstance(e, dict):
            continue
        if e.get("statut") not in admis:
            if e.get("statut") in ("brouillon", "en_relecture"):
                refusees.append({"id": e.get("id"), "raison": f"source pas encore relue (statut {e.get('statut')})"})
            continue
        sid, secteurs = e.get("id"), [str(t).lower() for t in e.get("secteurs") or []]
        if secteur and secteur not in secteurs and "tous" not in secteurs:
            continue
        try:
            chemin = resolve_fichier(os.path.join(dossier, "registre.json"), e.get("fichier", e.get("fichier_points")))
            with open(chemin, "rb") as f:
                brut = f.read()
        except FichierRefuse as err:
            refusees.append({"id": sid, "raison": str(err)})
            continue
        except OSError:
            refusees.append({"id": sid, "raison": "fichier de points illisible"})
            continue
        try:
            contenu = json.loads(brut.decode("utf-8"))
        except ValueError:
            refusees.append({"id": sid, "raison": "fichier de points illisible"})
            continue
        attendu = e.get("points_sha256")
        if attendu and hashlib.sha256(brut).hexdigest() != attendu:
            refusees.append({"id": sid, "raison": "fichier de points modifié depuis sa relecture (empreinte)"})
            continue
        liste = contenu.get("points") if isinstance(contenu, dict) else contenu
        if isinstance(contenu, dict) and not interne:
            # Points moved to the internal matrice file are never read here; the legacy tally keeps the client counters as they were.
            for cle, n in (contenu.get("hors_client") or {}).items():
                if cle in exclus and isinstance(n, int) and not isinstance(n, bool) and n > 0:
                    exclus[cle] += n
        if interne and e.get("fichier_matrice"):
            liste = list(liste or []) + _points_matrice(dossier, e, sid, refusees)
        libelle = e.get("libelle_client") or (f"guide {e['editeur']}" if e.get("editeur") else e.get("titre") or sid)
        avert = [] if e.get("statut") == "actif" else ["source pas encore relue : essai interne seulement"]
        if not attendu:
            avert.append("empreinte absente du registre")
        sources.append({"id": sid, "libelle": libelle, "edition": e.get("edition") or e.get("date_edition"),
                        "page_maturite": e.get("page_maturite"), "avertissements": avert})
        for p in liste or []:
            if not isinstance(p, dict):
                continue
            nature = p.get("nature")
            lus += 1
            if nature in ("repere", "hors_grille"):
                ecarte(p, nature)
                continue
            if nature != "pratique" or p.get("statut") != "actif":
                ecarte(p, "extrait")
                continue
            tags = [t.lower() for t in _tags(p.get("applicabilite"))]
            if not interne and not p.get("axe") and p.get("domaine"):  # point matrice-cca sans axe : jamais chez le client
                ecarte(p, "hors_secteur")
                continue
            if "tous" not in tags and (secteur is None or secteur not in tags):
                ecarte(p, "hors_secteur")
                continue
            sortie = {k: p.get(k) for k in CHAMPS_POINT}
            sortie.update({"source": libelle, "pages": _pages(p)})
            if interne:  # matrice-cca needs the domain of each point; client sectors keep their exact old output
                sortie.update({k: p[k] for k in ("domaine", "mesurable") if k in p})
            points.append(sortie)
    res = {"secteur": secteur, "secteurs_connus": connus, "sources": sources, "refusees": refusees,
           "points": points, "exclus": exclus}
    if interne:
        res.update(secteur_interne=True, exclus_detail=detail,
                   bilan_points={"lus": lus, "retenus": len(points), "exclus": len(detail)})
    return res


RE_RESPONSABLE = re.compile(r"^\s*(responsable|propriétaire|proprietaire|owner)\s*:\s*\S", re.I | re.M)
RE_VERSION = re.compile(r"^\s*(version|mise à jour|mis à jour|dernière mise à jour|updated)\s*:\s*\S", re.I | re.M)


def _a_des_essais(dossier):
    for nom in ("evals", "tests"):
        d = os.path.join(dossier, nom)
        if os.path.isdir(d) and any(os.scandir(d)):
            return True
    return any(re.search(r"eval", n, re.I) and n.endswith(".json") for n in os.listdir(dossier))


def releve(dossier):
    """Comptes sur un dossier de skills : présence d'essais, d'un responsable, d'une version. Lecture seule.

    Les skills sont numérotées dans l'ordre alphabétique de leur dossier ; aucun contenu n'est recopié."""
    try:
        os.listdir(dossier)  # un dossier présent mais illisible n'est pas un dossier vide
    except OSError:
        raise ValueError("dossier de skills illisible ou absent")
    erreurs = []
    trouves = []
    for racine, dirs, fichiers in os.walk(dossier, onerror=erreurs.append):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        if racine[len(dossier):].count(os.sep) > 4:
            dirs[:] = []
        if "SKILL.md" in fichiers:
            trouves.append(racine)
    if erreurs:
        raise ValueError(f"dossier de skills illisible en partie ({len(erreurs)} sous-dossier(s))")
    detail = []
    for n, racine in enumerate(sorted(trouves), 1):
        try:
            with open(os.path.join(racine, "SKILL.md"), encoding="utf-8") as f:
                texte = f.read()
        except (OSError, UnicodeDecodeError):
            detail.append({"skill": n, "lisible": False})
            continue
        detail.append({"skill": n, "lisible": True, "essais": _a_des_essais(racine),
                       "responsable": bool(RE_RESPONSABLE.search(texte)), "version": bool(RE_VERSION.search(texte))})
    lisibles = [d for d in detail if d["lisible"]]
    mesures = {f"skills_avec_{k}": {"vrai": sum(d[c] for d in lisibles), "total": len(lisibles)}
               for k, c in (("essais", "essais"), ("proprietaire", "responsable"), ("version", "version"))}
    if len(detail) > len(lisibles):  # un SKILL.md illisible rend chaque compte faux : il est porté par chaque mesure
        for m in mesures.values():
            m["illisibles"] = len(detail) - len(lisibles)
    return {"skills": len(detail), "illisibles": len(detail) - len(lisibles), "mesures": mesures, "detail": detail}


def releve_avec_racine(dossier, racine):
    """Relevé des skills + mesures d'une racine de projet (module à part : releve_projet.py, lecture seule)."""
    import importlib.util
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "releve_projet.py")
    spec = importlib.util.spec_from_file_location("releve_projet", chemin)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = releve(dossier)
    res["mesures"].update(mod.releve_projet(racine)["mesures"])
    return res


def score_compte(vrai, total):
    """Score 0 à 3 d'un compte : aucun = 0, tous = 3, au moins la moitié = 2, sinon 1."""
    _entier(total, 1, 10**6, "le total du compte")
    _entier(vrai, 0, total, "le compte")
    if vrai == 0:
        return 0
    if vrai == total:
        return 3
    return 2 if 2 * vrai >= total else 1


def _preuve_refusee(preuve):
    preuve = _espaces(preuve)
    return [nom for motif, nom in INTERDIT_PREUVE if motif.search(preuve)] + (["nom de personne"] if _civilite_nom(preuve) else [])


def _chaines(obj):
    if isinstance(obj, dict):
        return [x for v in obj.values() for x in _chaines(v)] + [k for k in obj if isinstance(k, str)]
    if isinstance(obj, list):
        return [x for v in obj for x in _chaines(v)]
    return [obj] if isinstance(obj, str) else []


def _hors_releve(textes, nb_skills):
    """« skill n° k » cité alors que le relevé n'a que nb_skills skills : la preuve n'existe pas à cet endroit."""
    if not nb_skills:
        return False
    return any(int(n) > nb_skills or int(n) == 0 for t in textes for n in re.findall(r"skills? n° ?(\d+)", t))


def _qui(l, p):
    """Une ligne courte : ce que l'agent a fait, ce que le programme a fait (partage du point)."""
    e = l["etat"]
    if e == "non applicable":
        return "agent : jugé non applicable ; programme : exclu du total"
    if "preuve refusée" in (l.get("raison") or ""):
        return "agent : preuve citée ; programme : preuve refusée"
    if e == NON_EVALUE:
        return "agent : aucune preuve trouvée ; programme : non compté"
    if e == "déclaré, non vérifié":
        return "agent : réponse lue ; programme : non compté (déclaration seule)"
    plafond = any("plafonné" in a for a in l["avertissements"])
    if l["calcul"] == "programme":
        if l.get("releve"):
            return "programme : relevé des skills, compte et note"
        return f"agent : {l['compte']['total']} éléments relevés ; programme : compte et note"
    if plafond:
        return "agent : réponse lue et jugée ; programme : plafonné à 1, total"
    return "agent : preuve lue et jugée ; programme : preuve contrôlée, total"


def _noter_point(p, mesures, nb_skills=0, motifs=()):
    sortie = {"id": p.get("id"), "source": p.get("source"), "pages": p.get("pages") or [], "niveau": p.get("niveau"),
              "axe": p.get("axe"), "prealable": bool(p.get("prealable")), "score": None, "avertissements": []}
    notation = p.get("notation") if isinstance(p.get("notation"), dict) else {}
    genre = notation.get("type")
    if genre not in ("code", "jugement"):
        raise ValueError(f"point {p.get('id')} : notation « code » ou « jugement » attendue")
    sortie["calcul"] = "programme" if genre == "code" else "jugement"
    if p.get("applicable") is False:
        sortie.update(etat="non applicable", raison=(p.get("raison") or "").strip() or "raison non donnée")
        return sortie
    preuve = p.get("preuve").strip() if isinstance(p.get("preuve"), str) else ""
    type_preuve, prevus = p.get("type_preuve"), p.get("preuves") or []
    compte = None
    if genre == "code":
        nom = notation.get("mesure")
        if nom and nom in mesures:
            compte, type_preuve = mesures[nom], "skills"
            sortie["releve"] = True
            if isinstance(compte, dict) and compte.get("illisibles"):
                sortie.update(etat=NON_EVALUE, raison=f"{compte['illisibles']} fichier(s) SKILL.md illisible(s) dans le "
                                                      "dossier des skills : le compte serait faux")
                return sortie
            if isinstance(compte, dict) and compte.get("total") == 0:
                # Dossier des skills lu mais vide : le critère du point vaut 0, ce n'est pas un « non évalué ».
                sortie.update(etat="noté", score=0, preuve="dossier des skills lu : 0 skill",
                              compte={"vrai": 0, "total": 0})
                return sortie
            preuve = preuve or f"relevé des skills : {compte['vrai']} sur {compte['total']}"
        elif isinstance(p.get("elements"), list) and p["elements"]:
            elements = p["elements"]
            if not all(isinstance(x, dict) and isinstance(x.get("ok"), bool) and str(x.get("emplacement") or "").strip()
                       for x in elements):
                raise ValueError(f"point {p.get('id')} : chaque élément a un « emplacement » et « ok » (vrai ou faux)")
            refus = sorted({r for x in elements for r in _preuve_refusee(str(x["emplacement"]))}
                           | ({"nom de personne"} if _nom_connu(" ".join(str(x["emplacement"]) for x in elements), motifs) else set()))
            if refus:
                sortie.update(etat=NON_EVALUE, preuve="", raison="preuve refusée : " + ", ".join(refus) + " dans un élément")
                return sortie
            if _hors_releve([str(x["emplacement"]) for x in elements], nb_skills):
                sortie.update(etat=NON_EVALUE, raison="un élément cite une skill absente du relevé")
                return sortie
            compte = {"vrai": sum(1 for x in elements if x["ok"]), "total": len(elements)}
        elif nom:
            sortie.update(etat=NON_EVALUE, raison="aucun relevé des skills lisible")
            return sortie
    sortie["preuve"] = preuve
    if type_preuve is not None and type_preuve not in TYPES_PREUVE:
        raise ValueError(f"point {p.get('id')} : type de preuve inconnu {type_preuve!r}")
    refus = _preuve_refusee(preuve) + (["nom de personne"] if _nom_connu(preuve, motifs) else [])
    if refus:
        sortie.update(etat=NON_EVALUE, preuve="", raison="preuve refusée : " + ", ".join(refus) + " dans la preuve")
        return sortie
    if _hors_releve([preuve], nb_skills):
        sortie.update(etat=NON_EVALUE, preuve="", raison="la preuve cite une skill absente du relevé")
        return sortie
    if len(preuve) < MIN_PREUVE or type_preuve is None:
        sortie.update(etat=NON_EVALUE, raison="aucune preuve écrite")
        if p.get("score") is not None:
            sortie["avertissements"].append("score donné sans preuve écrite : non compté")
        return sortie
    if type_preuve not in prevus:
        if type_preuve == "declaration":
            sortie.update(etat="déclaré, non vérifié", raison="seule une déclaration, alors que le point demande : "
                          + ", ".join(t for t in prevus))
        else:
            sortie.update(etat=NON_EVALUE, raison=f"preuve de type « {type_preuve} », non prévue par ce point")
        return sortie
    if genre == "code":
        if compte is None:
            sortie.update(etat=NON_EVALUE, raison="aucun élément compté pour un point noté par le programme")
            return sortie
        score = score_compte(compte.get("vrai"), compte.get("total"))
        if p.get("score") is not None and p.get("score") != score:
            sortie["avertissements"].append("score donné à la main ignoré : le programme note les points « code »")
        sortie["compte"] = {"vrai": compte["vrai"], "total": compte["total"]}
    else:
        if p.get("score") is None:
            sortie.update(etat=NON_EVALUE, raison="aucun score donné")
            return sortie
        score = _entier(p.get("score"), 0, 3, f"score de {p.get('id')}")
    if type_preuve == "declaration" and score > 1:
        score = 1
        sortie["avertissements"].append("plafonné à 1 : une déclaration seule ne vaut pas un fichier")
    sortie.update(etat="noté", score=score)
    return sortie


def _maturite(lignes, page, libelle=None):
    par_niveau = {}
    for l in lignes:
        if isinstance(l["niveau"], int) and 1 <= l["niveau"] <= 4 and l["etat"] != "non applicable":
            par_niveau.setdefault(l["niveau"], []).append(l)
    etape, repose = 0, []
    for n in range(1, 5):
        if n not in par_niveau:  # aucune pratique à cette étape (souvent l'étape 1 : usage ponctuel)
            if n > max(par_niveau, default=0):
                break
            etape = n
            continue
        notes = [l for l in par_niveau[n] if l["etat"] == "noté"]
        if not notes or any(l["score"] < 2 for l in notes):
            break
        etape, repose = n, repose + [l["id"] for l in notes]
    suivant = [l for l in par_niveau.get(etape + 1, [])]
    bloque = [l["id"] for l in suivant if l["etat"] == "noté" and l["score"] < 2]
    a_verifier = [l["id"] for n in range(1, etape + 2) for l in par_niveau.get(n, []) if l["etat"] != "noté"]
    ref = f" ({libelle + ', ' if libelle else ''}p. {page})" if page else ""
    if not par_niveau:
        phrase = "Étape de maturité non établie : aucun point noté ne porte d'étape."
    else:
        phrase = f"Étape de maturité{ref} : {etape} sur 4"
        if repose:
            phrase += f" — repose sur {', '.join(repose)}"
        else:
            phrase += " — aucune pratique notée ne la confirme" if etape else " — aucune étape atteinte"
        if bloque:
            phrase += f" ; bloquée par {', '.join(bloque)}"
        if a_verifier:
            phrase += f" ; non vérifié : {', '.join(a_verifier)}"
        phrase += "."
    return {"etape": etape if par_niveau else None, "sur": 4, "repose_sur": repose, "bloquee_par": bloque,
            "non_verifies": a_verifier, "phrase": phrase}


def calculer_pratiques(donnees):
    if not isinstance(donnees, dict) or not isinstance(donnees.get("points"), list):
        raise ValueError("le calcul doit contenir une liste « points »")
    rel = donnees.get("releve") if isinstance(donnees.get("releve"), dict) else {}
    mesures = rel.get("mesures") if isinstance(rel.get("mesures"), dict) else {}
    vus, lignes = set(), []
    for p in donnees["points"]:
        if not isinstance(p, dict) or not p.get("id"):
            raise ValueError("chaque point doit avoir un « id »")
        if p["id"] in vus:
            raise ValueError(f"point en double : {p['id']}")
        vus.add(p["id"])
        ligne = _noter_point(p, mesures, rel.get("skills") if isinstance(rel.get("skills"), int) else 0,
                             _motifs_noms(donnees.get("noms_connus") or []))
        ligne["qui"] = _qui(ligne, p)
        lignes.append(ligne)
    applicables = [l for l in lignes if l["etat"] != "non applicable"]
    notes = [l for l in applicables if l["etat"] == "noté"]
    rang = {"noté": 0, "déclaré, non vérifié": 1, NON_EVALUE: 2}
    applicables.sort(key=lambda l: (l["niveau"] if isinstance(l["niveau"], int) else 9, rang[l["etat"]],
                                    l["score"] if l["score"] is not None else 9, str(l["id"])))
    hors = sorted((l for l in lignes if l["etat"] == "non applicable"), key=lambda l: str(l["id"]))
    total, maximum = sum(l["score"] for l in notes), 3 * len(notes)
    compte = {e: sum(1 for l in lignes if l["etat"] == e) for e in ETATS}
    base = f"Fondé sur {len(notes)} point{'s' if len(notes) > 1 else ''} noté{'s' if len(notes) > 1 else ''} sur {len(applicables)} applicable{'s' if len(applicables) > 1 else ''}"
    pluriel = {NON_EVALUE: "non évalués", "déclaré, non vérifié": "déclarés, non vérifiés", "non applicable": "non applicables"}
    details = [f"{compte[e]} {pluriel[e] if compte[e] > 1 else e}" for e in (NON_EVALUE, "déclaré, non vérifié", "non applicable")
               if compte[e]]
    base += (" (" + " ; ".join(details) + ")" if details else "") + "."
    par_axe = {}
    for l in notes:
        if l["axe"] in AXES:
            par_axe.setdefault(l["axe"], []).append(l["id"])
    return {"points": applicables + hors, "ordre": [l["id"] for l in applicables],
            "ecarts": [l["id"] for l in applicables if l["etat"] == "noté" and l["score"] < 2],
            "total": total, "maximum": maximum, "notes": len(notes), "applicables": len(applicables),
            "etats": compte, "base": base, "par_axe": par_axe,
            "maturite": _maturite(lignes, donnees.get("page_maturite"), donnees.get("source_maturite"))}


# --- matrice-cca : total par domaine du guide (jamais mêlé aux 5 axes de la grille Bubble) -----------------------
DOMAINES = [f"F{i}" for i in range(1, 6)] + [f"P{i}" for i in range(1, 8)]
TYPES_PREUVE_CCA = ["fichier", "trace", "declaration", "code"]


def _verdict_independant(v, note_par):
    """A 3 needs a recorded verdict that approves (valide / OK) from a named reader other than the named scorer."""
    return (isinstance(v, dict) and isinstance(v.get("lecteur"), str) and v["lecteur"].strip() != ""
            and isinstance(v.get("verdict"), str) and v["verdict"].strip().casefold() in ("valide", "ok")
            and isinstance(note_par, str) and note_par.strip() != ""
            and v["lecteur"].strip().casefold() != note_par.strip().casefold())


def _ligne_cca_code(p, mesures, nb_skills, motifs):
    """Point « code » : le score vient du relevé, via _noter_point ; un score tapé est refusé, jamais un 0 par défaut."""
    if p.get("score") is not None:
        raise ValueError(f"point {p['id']} : score à la main refusé : le programme note ce point d'après le relevé")
    l = {"id": p["id"], "domaine": p["domaine"], "type_preuve": "code", "preuve": "", "score": None,
         "etat": NON_EVALUE, "avertissements": []}
    nom = p["notation"]["mesure"]
    if mesures is None:
        l["raison"] = "relevé absent"
    elif not isinstance(mesures.get(nom), dict) or mesures[nom].get("non_evalue"):
        l["raison"] = "mesure absente/illisible"
    elif mesures[nom].get("total") == 0:
        l["raison"] = "rien à mesurer"  # total 0 : hors du maximum (matrice-cca seulement ; pratiques inchangé)
    else:
        r = _noter_point(p, mesures, nb_skills, motifs)
        for k in ("etat", "score", "preuve", "raison", "compte"):
            if k in r:
                l[k] = r[k]
        l["avertissements"] = r["avertissements"]
    return l


def calculer_matrice_cca(donnees):
    if not isinstance(donnees, dict) or not isinstance(donnees.get("points"), list):
        raise ValueError("le calcul doit contenir une liste « points »")
    rel = donnees.get("releve") if isinstance(donnees.get("releve"), dict) else None
    mesures = (rel.get("mesures") if isinstance(rel.get("mesures"), dict) else {}) if rel is not None else None
    nb_skills = rel.get("skills") if rel and isinstance(rel.get("skills"), int) else 0
    motifs = _motifs_noms(donnees.get("noms_connus") or [])
    vus, lignes = set(), []
    for p in donnees["points"]:
        if not isinstance(p, dict) or not p.get("id"):
            raise ValueError("chaque point doit avoir un « id »")
        if p["id"] in vus:
            raise ValueError(f"point en double : {p['id']}")
        vus.add(p["id"])
        if p.get("domaine") not in DOMAINES:
            raise ValueError(f"point {p['id']} : domaine attendu parmi {', '.join(DOMAINES)}")
        notation = p.get("notation") if isinstance(p.get("notation"), dict) else {}
        if notation.get("type") == "code" and notation.get("mesure"):
            lignes.append(_ligne_cca_code(p, mesures, nb_skills, motifs))
            continue
        if p.get("type_preuve") not in TYPES_PREUVE_CCA:
            raise ValueError(f"point {p['id']} : type de preuve parmi {', '.join(TYPES_PREUVE_CCA)}")
        preuve = p.get("preuve").strip() if isinstance(p.get("preuve"), str) else ""
        l = {"id": p["id"], "domaine": p["domaine"], "type_preuve": p["type_preuve"], "preuve": preuve, "score": None,
             "etat": NON_EVALUE, "avertissements": []}
        score = None if p.get("score") is None else _entier(p["score"], 0, 3, f"score de {p['id']}")
        refus = _preuve_refusee(preuve)
        if refus:
            l.update(preuve="", raison="preuve refusée : " + ", ".join(refus))
        elif len(preuve) < MIN_PREUVE:
            l["raison"] = "aucune preuve écrite"
        elif score is None:
            l["raison"] = "aucun score donné"
        else:
            if p["type_preuve"] == "declaration" and score > 1:
                score = 1
                l["avertissements"].append("plafonné à 1 : une déclaration seule ne vaut pas un fichier")
            if score == 3 and not _verdict_independant(p.get("verdict_independant"),
                                                         p.get("note_par") or donnees.get("note_par")):
                score = 2
                l["avertissements"].append("plafonné à 2 : un 3 demande un verdict indépendant enregistré "
                                           "(verdict_independant : lecteur autre que note_par, verdict valide ou OK)")
            l.update(etat="noté", score=score)
        lignes.append(l)
    domaines = {}
    for d in DOMAINES:
        dl = [l for l in lignes if l["domaine"] == d]
        notes = [l for l in dl if l["etat"] == "noté"]
        if dl:
            domaines[d] = {"total": sum(l["score"] for l in notes), "maximum": 3 * len(notes), "notes": len(notes),
                           "non_evalues": len(dl) - len(notes)}
    return {"points": lignes, "domaines": domaines}


# --- Contrôle du brouillon avant écriture ---------------------------------------------------------------------
SECURITE = ("Il ne teste pas la sécurité en profondeur (accès, secrets, attaques) : ce travail appartient à des "
            "spécialistes, et cet audit ne doit pas être lu comme une garantie.")
GUIDE = "Ces pratiques sont celles que décrit le guide ; elles ne sont ni une norme ni une garantie."
# Mots écrits par morceaux : ce fichier est lui-même relu par les contrôles de mots interdits de l'extension.
MOT_INTERDIT = re.compile("s\u00e9curis\u00e9e?|certifi\u00e9e?", re.I)
VENTE = re.compile(r"\boffres?\b|[ée]closion|[ée]volution\b|\u20ac|\bpri" r"x\b|\btari" "f", re.I)
PARTIE_PRATIQUES = "6. Pratiques du guide"


def _sections(texte):
    out, cur = {}, None
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            cur = ligne[3:].strip()
            out[cur] = []
        elif cur:
            out[cur].append(ligne)
    return {k: "\n".join(v) for k, v in out.items()}


def _dernier_json(texte):
    blocs = re.findall(r"```json\n(.*?)\n```", texte, re.S)
    return json.loads(blocs[-1]) if blocs else None


def controle_pratiques(texte):
    """Problèmes de la partie 6 : chaque ligne, état, preuve, page, total et étape sont ceux du programme."""
    p = []
    s6 = _sections(texte).get(PARTIE_PRATIQUES)
    if s6 is None:
        return ["partie 6 absente"]
    try:
        calc = _dernier_json(s6)
        res = calculer_pratiques(calc) if calc is not None else None
    except ValueError as e:
        return [f"partie 6 : calcul illisible ({e})"]
    if res is None:
        return ["partie 6 : calcul absent"]
    if GUIDE not in s6:
        p.append("partie 6 : phrase « pratiques décrites par le guide » absente")
    if VENTE.search(s6.split("```json")[0]):
        p.append("partie 6 : nom d'offre ou somme dans le rapport")
    par_id = {l["id"]: l for l in res["points"]}
    lignes = []
    for ligne in s6.splitlines():
        cells = [c.strip() for c in ligne.strip().strip("|").split("|")] if ligne.startswith("|") else []
        if len(cells) == 7 and cells[0] in par_id:
            lignes.append(cells)
    if [c[0] for c in lignes] != res["ordre"]:
        p.append("partie 6 : lignes absentes ou pas dans l'ordre du programme")
    for pid, _prat, etape, etat, preuve, qui, source in lignes:
        l = par_id[pid]
        attendu = f"{l['score']}/3" if l["etat"] == "noté" else l["etat"]
        if etat != attendu:
            p.append(f"partie 6 : {pid} affiche « {etat} », le programme dit « {attendu} »")
        if l["etat"] in ("noté", "déclaré, non vérifié") and len(preuve) < MIN_PREUVE:
            p.append(f"partie 6 : {pid} sans emplacement de preuve")
        if _preuve_refusee(preuve):
            p.append(f"partie 6 : {pid} : montant, adresse ou téléphone dans la preuve")
        if not re.search(r"p\. \d", source) or not all(str(x) in source for x in l["pages"]):
            p.append(f"partie 6 : {pid} : guide et page absents")
        if qui != l["qui"]:
            p.append(f"partie 6 : {pid} : « qui a fait quoi » différent du programme")
        if str(l["niveau"] or "") != etape.strip():
            p.append(f"partie 6 : {pid} : étape différente du point")
    for l in res["points"]:
        if l["etat"] == "non applicable":
            if any(c[0] == l["id"] for c in lignes):
                p.append(f"partie 6 : {l['id']} non applicable compté dans le tableau")
            if not re.search(rf"Non applicable \(non compté\) :.*{re.escape(l['id'])}", s6):
                p.append(f"partie 6 : {l['id']} non applicable non signalé")
    if f"Total : {res['total']} sur {res['maximum']}" not in s6 or res["base"] not in s6:
        p.append("partie 6 : total ou base différents du programme")
    if res["maturite"]["phrase"] not in s6:
        p.append("partie 6 : étape de maturité absente ou différente du programme")
    return p


def controle(texte, noms_connus=()):
    """Contrôle du brouillon d'audit avant de l'écrire : peut répondre non. N'écrit rien.

    noms_connus : noms de personnes lus dans les fichiers du cabinet ; aucun ne doit figurer dans le brouillon."""
    p, secs = [], _sections(texte)
    motifs = _motifs_noms(noms_connus)
    if any(m.search(texte) for m in motifs):
        p.append("nom de personne connu du cabinet dans le brouillon")
    if '"noms_connus"' in texte:
        p.append("la liste des noms connus ne doit pas être recopiée dans le document")
    hors_json = re.sub(r"```json\n.*?\n```", "", texte, flags=re.S)  # tout le texte lu par le client, sauf les calculs
    if _civilite_nom(hors_json):
        p.append("nom de personne dans le brouillon (civilité suivie d'un nom)")
    chaines = []
    for bloc in re.findall(r"```json\n(.*?)\n```", texte, re.S):
        try:
            chaines += _chaines(json.loads(bloc))
        except ValueError:
            p.append("bloc json illisible dans le brouillon")
    refus = sorted({r for c in chaines for r in _preuve_refusee(c)})
    if refus:
        p.append("dans un bloc de calcul : " + ", ".join(refus))
    if motifs and any(m.search(c) for m in motifs for c in chaines):
        p.append("nom de personne connu du cabinet dans un bloc de calcul")
    verifies = (f"noms relevés dans vos fichiers ({len({n for n in noms_connus if isinstance(n, str) and n.strip()})}), "
                if motifs else "")
    note = (f"Contrôle des noms : {verifies}civilités suivies d'un nom, montants, e-mails, téléphones, noms de fichiers — "
            "vérifiés par programme." + ("" if motifs else " Aucune liste de noms relevés dans vos fichiers n'a été fournie.")
            + f" Ne sont pas vérifiables par programme : {LIMITES_NOMS[0]}, et {LIMITES_NOMS[1]}.")
    if SECURITE not in " ".join(secs.get("Ce que cet audit ne couvre pas", "").split()):
        p.append("paragraphe fixe « Ce que cet audit ne couvre pas » absent ou modifié")
    if MOT_INTERDIT.search(texte):
        p.append("mot interdit employé (promesse de s\u00e9curit\u00e9 ou de certification)")
    s2 = next((v for k, v in secs.items() if k.startswith("2. Notation")), None)
    if s2 is not None:
        try:
            calc = _dernier_json(s2)
            r = calculer_notes(calc) if calc is not None else None
        except ValueError as e:
            r = None
            p.append(f"partie 2 : calcul illisible ({e})")
        if r is None:
            p.append("partie 2 : calcul absent") if not any(x.startswith("partie 2") for x in p) else None
        elif f"Total : {r['total']} sur {r['maximum']}" not in s2 or f"Note : {r['note']}" not in s2:
            p.append("partie 2 : total ou note différents du calcul")
    if PARTIE_PRATIQUES in secs:
        p += controle_pratiques(texte)
        if note not in texte:
            p.append("ligne « Contrôle des noms » absente ou différente (à recopier dans « Comment la note a été calculée »)")
    return {"ok": not p, "problemes": p, "noms": note}


def _lire(chemin):
    try:
        if chemin == "-":  # entrée standard : portable, aucun fichier de travail
            return json.load(sys.stdin)
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        raise ValueError(f"fichier illisible : {chemin} ({e})")


def main(argv):
    try:
        if len(argv) == 3 and argv[1] == "notes":
            res = calculer_notes(_lire(argv[2]))
        elif len(argv) == 3 and argv[1] == "matrice":
            res = calculer_matrice(_lire(argv[2]))
        elif len(argv) == 3 and argv[1] == "matrice-cca":
            res = calculer_matrice_cca(_lire(argv[2]))
        elif len(argv) == 3 and argv[1] == "pratiques":
            res = calculer_pratiques(_lire(argv[2]))
        elif argv[1:2] == ["sources"] and 3 <= len(argv) <= 5:
            reste = [a for a in argv[3:] if a != "--relecture"]
            if len(reste) > 1:
                print(__doc__, file=sys.stderr)
                return 2
            res = charger_sources(argv[2], reste[0] if reste else None, "--relecture" in argv[3:])
        elif argv[1:] == ["controle", "-"]:
            brut = sys.stdin.read()
            try:
                entree = json.loads(brut)
            except ValueError:
                entree = None
            if isinstance(entree, dict) and isinstance(entree.get("brouillon"), str):
                res = controle(entree["brouillon"], entree.get("noms_connus") or [])
            else:
                res = controle(brut)
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res["ok"] else 1
        elif len(argv) == 3 and argv[1] == "releve":
            res = releve(argv[2])
        elif len(argv) == 5 and argv[1] == "releve" and argv[3] == "--racine":
            res = releve_avec_racine(argv[2], argv[4])
        elif len(argv) == 4 and argv[1] == "cellule":
            res = cellule(int(argv[2]), int(argv[3]))
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
