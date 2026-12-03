#!/usr/bin/env python3
"""Relevé d'une RACINE DE PROJET, en lecture seule (bibliothèque standard seulement).

Mesures de niveau 1 : des comptes et des emplacements, jamais un contenu recopié. Chaque mesure a la forme
{"vrai", "total", ...} que noter.py note déjà. Un fichier ou une racine illisible donne « non évalué » avec la raison
(clés « illisibles » + « non_evalue »), jamais 0. Les fichiers de secrets (.env, clés, *.pem ; les *.sops.* chiffrés à part, sans faute) sont comptés
d'après leur NOM et ne sont jamais ouverts.

Usage : noter.py releve DOSSIER --racine RACINE   (ou : releve_projet.py RACINE)
"""
import fnmatch
import json
import os
import re
import sys

MESURES_PROJET = (
    "projet_skills_outils_restreints", "projet_skills_declencheur", "projet_claude_md_ecrit",
    "projet_regles_par_chemin", "projet_secrets_en_config", "projet_fichiers_secrets",
    "projet_regle_injection", "projet_agents_modele", "projet_agents_outils",
    "projet_mcp_configure", "projet_evals_non_vide",
    # étape S6 (#4185) : une mesure par point « code » dont le critère n'était lu par aucune mesure ci-dessus
    "projet_skills_argument_hint", "projet_regles_glob_recursif", "projet_mcp_jetons_par_variable",
    "projet_claude_md_decoupe", "projet_commandes_suivies", "projet_ci_claude_p", "projet_ci_sortie_json",
)
IGNORES = {".git", "node_modules", ".venv", "__pycache__"}
FICHIERS_SECRETS = (".env", ".env.*", "*.sops.*", "*.pem", "*.key", "id_rsa", "id_ed25519", "id_ecdsa")
CHIFFRES = "*.sops.*"  # coffre chiffré (standard de la flotte) : compté à part, jamais une faute
MODELES_PUBLICS = (".env.example", ".env.sample", ".env.template")
RE_DECLENCHEUR = re.compile(r"\b(use when|use this|use for|when the user|quand|lorsque|d[ée]clench|trigger)", re.I)
NOMS_SECRETS = ("token", "secret", "password", "passwd", r"api[_-]?key", "apikey", r"private[_-]?key")
RE_SECRET_CLE = re.compile(r"""["']?[\w.-]*(""" + "|".join(NOMS_SECRETS) + r""")[\w.-]*["']?\s*[:=]\s*["']?([^\s"',}]*)""", re.I)
RE_SECRET_VALEUR = re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|xox[bp]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16})\b")
RE_VARIABLE = re.compile(r"^(\$\{?[A-Za-z_]\w*\}?|<.*>|\.{3}|x+|changeme|your[-_].*|todo|null|none|true|false|\d+|)$", re.I)


class Illisible(Exception):
    pass


def _lire(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise Illisible(type(e).__name__)


def _entete(texte):
    """Clés de premier niveau de l'en-tête « --- » (valeur = ligne + lignes de suite). {} si aucun en-tête."""
    lignes = texte.replace("\r\n", "\n").split("\n")
    if not lignes or lignes[0].strip() != "---":
        return {}
    cles, cle = {}, None
    for l in lignes[1:]:
        if l.strip() == "---":
            break
        m = re.match(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$", l)
        if m:
            cle = m.group(1).lower()
            cles[cle] = m.group(2).strip()
        elif cle and l.strip():
            cles[cle] = (cles[cle] + " " + l.strip()).strip()
    return cles


def _utile(v):
    return v.strip("'\" >|-[]") != ""


def _fichiers(racine, sous, motif):
    d = os.path.join(racine, *sous)
    if not os.path.isdir(d):
        return []
    return sorted(os.path.join(d, n) for n in os.listdir(d)
                  if fnmatch.fnmatch(n, motif) and os.path.isfile(os.path.join(d, n)))


def _skills(racine):
    trouves = []
    for sous in ((".claude", "skills"), ("skills",)):
        d = os.path.join(racine, *sous)
        if os.path.isdir(d):
            trouves += [os.path.join(d, n, "SKILL.md") for n in sorted(os.listdir(d))
                        if os.path.isfile(os.path.join(d, n, "SKILL.md"))]
    return trouves


def _compte(chemins, test, concerne=None):
    """vrai/total sur des fichiers ; un fichier illisible rend le compte « non évalué ».
    `concerne` : seuls les fichiers qui passent ce filtre entrent dans le total (le critère ne vise qu'eux)."""
    vrai, illisibles, vus = 0, 0, 0
    for c in chemins:
        try:
            texte = _lire(c)
        except Illisible:
            illisibles += 1
            continue
        if concerne is not None and not concerne(texte):
            continue
        vus += 1
        vrai += bool(test(texte))
    m = {"vrai": vrai, "total": vus}
    if illisibles:
        m.update(illisibles=illisibles, non_evalue=f"{illisibles} fichier(s) illisible(s) : le compte serait faux")
    return m


def _nom_secret(chemin):
    n = os.path.basename(chemin)
    return any(fnmatch.fnmatch(n, p) for p in FICHIERS_SECRETS) and n not in MODELES_PUBLICS


def _secrets_config(racine):
    configs = sorted(set(_fichiers(racine, (".claude",), "*.json") + _fichiers(racine, (), ".mcp.json")
                         + _fichiers(racine, (), "settings*.json")))
    configs = [c for c in configs if not _nom_secret(c)]  # avant toute lecture : un nom de secret n'est jamais ouvert
    emplacements, propres, illisibles = [], 0, 0
    for c in configs:
        try:
            texte = _lire(c)
        except Illisible:
            illisibles += 1
            continue
        lieux = []
        for n, l in enumerate(texte.splitlines(), 1):
            m = RE_SECRET_CLE.search(l)
            if RE_SECRET_VALEUR.search(l) or (m and not RE_VARIABLE.match(m.group(2).strip())):
                lieux.append(f"{os.path.relpath(c, racine)}:{n}")  # emplacement seulement, jamais la valeur
        emplacements += lieux
        propres += not lieux
    m = {"vrai": propres, "total": len(configs) - illisibles, "nombre": len(emplacements), "emplacements": emplacements}
    if illisibles:
        m.update(illisibles=illisibles, non_evalue=f"{illisibles} fichier(s) de configuration illisible(s)")
    return m


def _fichiers_secrets(racine):
    """Comptés d'après leur nom seulement : aucun open() sur ces fichiers."""
    trouves, chiffres = [], []
    for dossier, dirs, noms in os.walk(racine):
        dirs[:] = sorted(d for d in dirs if d not in IGNORES)
        for n in sorted(noms):
            if _nom_secret(n):
                (chiffres if fnmatch.fnmatch(n, CHIFFRES) else trouves).append(os.path.relpath(os.path.join(dossier, n), racine))
    # seuls les noms en clair (.env, *.pem, *.key, id_*) sont une faute ; les *.sops.* sont rapportés à part
    return {"vrai": int(not trouves), "total": 1, "nombre": len(trouves), "emplacements": trouves,
            "chiffres": len(chiffres), "emplacements_chiffres": chiffres}


def _claude_md_ecrit(texte):
    """Des règles écrites : au moins 3 lignes de contenu hors titres et hors TODO, 60 caractères en tout."""
    utiles = [l for l in (x.strip() for x in texte.splitlines())
              if l and not l.startswith("#") and not re.match(r"^[-*]?\s*(todo|tbd|à faire|a faire|fixme)\b", l, re.I)]
    return len(utiles) >= 3 and sum(len(l) for l in utiles) >= 60


def _regle_injection(texte):
    return any(re.search(r"instruction|consigne|ordre", l, re.I) and re.search(r"\b(data|donn[ée]es?)\b", l, re.I)
               and re.search(r"\b(never|jamais|not|pas)\b|n'|ne ", l, re.I) for l in texte.splitlines())


def _mcp(racine):
    chemin = os.path.join(racine, ".mcp.json")
    if not os.path.isfile(chemin):
        return {"vrai": 0, "total": 1}
    try:
        donnees = json.loads(_lire(chemin))
    except (Illisible, ValueError) as e:
        raison = ".mcp.json illisible" if isinstance(e, Illisible) else ".mcp.json n'est pas du JSON valide"
        return {"vrai": 0, "total": 0, "illisibles": 1, "non_evalue": raison}
    serveurs = donnees.get("mcpServers") if isinstance(donnees, dict) else None
    return {"vrai": int(isinstance(serveurs, dict) and len(serveurs) > 0), "total": 1}


def _evals(racine):
    d = os.path.join(racine, "evals")
    if not os.path.isdir(d):
        return {"vrai": 0, "total": 1}
    erreurs = []
    for _, _, noms in os.walk(d, onerror=erreurs.append):
        if noms:
            return {"vrai": 1, "total": 1}
    if erreurs:
        return {"vrai": 0, "total": 0, "illisibles": 1, "non_evalue": "dossier evals illisible"}
    return {"vrai": 0, "total": 1}


# ---- étape S6 : mesures des points CCA « code » -------------------------------------------------------------------
RE_PARAMETRE = re.compile(r"\$ARGUMENTS\b|\$\{ARGUMENTS\}|(?<![\w$])\$[1-9]\b")
RE_GLOB_RECURSIF = re.compile(r"\*\*/\*\.[\w{},.]+")
GROS_CLAUDE_MD = 200  # lignes : au-delà, le fichier est « gros » (repère de la documentation Claude Code)
RE_CLAUDE_APPEL = re.compile(r"(?:^|[\s;&|(`'\"])((?:npx\s+)?claude)\s+([^\n]*)")
RE_CLAUDE_AUTRE = re.compile(r"^(mcp|config|doctor|update|install|login|logout|migrate-installer|--version|-v|--help|-h)\b")
RE_OPTION_P = re.compile(r"(?:^|\s)(?:-p|--print)(?=\s|$|=)")
RE_SORTIE_JSON = re.compile(r"--output-format(?:\s+|=)[\"']?json(?![\w-])")
RE_SCHEMA = re.compile(r"--json-schema(?=\s|=|$)")
RE_PUBLIE = re.compile(r"gh\s+pr\s+(?:comment|review)\b|gh\s+api\b[^\n]*(?:/comments|/reviews)|createReviewComment|"
                       r"createComment|pulls/[^\s]*/(?:comments|reviews)|merge_requests/[^\s]*/notes")
RE_JETON_CLE = re.compile(r"(" + "|".join(NOMS_SECRETS) + r"|authorization|bearer)", re.I)


def _corps(texte):
    """Le texte d'une skill sans son en-tête « --- »."""
    lignes = texte.replace("\r\n", "\n").split("\n")
    if lignes and lignes[0].strip() == "---":
        for i, l in enumerate(lignes[1:], 1):
            if l.strip() == "---":
                return "\n".join(lignes[i + 1:])
    return "\n".join(lignes)


def _skills_argument_hint(skills):
    """Des skills qui prennent un paramètre ($ARGUMENTS, $1…), ceux qui affichent une indication (argument-hint)."""
    return _compte(skills, lambda t: _utile(_entete(t).get("argument-hint", "")),
                   concerne=lambda t: bool(RE_PARAMETRE.search(_corps(t))))


def _regles_glob_recursif(regles):
    """Au moins une règle dont `paths` porte un motif « **/*.ext » (un type de fichier, quel que soit le dossier)."""
    m = _compte(regles, lambda t: RE_GLOB_RECURSIF.search(_entete(t).get("paths", "")))
    m.update(vrai=int(m["vrai"] > 0), total=1 if not m.get("illisibles") or m["vrai"] else m["total"])
    return m


RE_REF_VARIABLE = re.compile(r"\$\{[A-Za-z_]\w*(?::-[^}]*)?\}|\$[A-Za-z_]\w*")


def _jetons_serveur(valeur, cle=""):
    """Les jetons que porte ce serveur MCP (en-tête, env, argument) : une liste de booléens, vrai = écrit en clair.
    Un champ compte comme jeton si sa clé nomme un secret ou si sa valeur a la forme d'un secret connu ; il est
    propre seulement si c'est une référence de variable (${VAR}). Les mots « Bearer » / « Basic » seuls ne sont pas un jeton."""
    if isinstance(valeur, dict):
        return [x for k, v in valeur.items() for x in _jetons_serveur(v, k)]
    if isinstance(valeur, list):
        return [x for v in valeur for x in _jetons_serveur(v, cle)]
    if isinstance(valeur, str):
        if RE_SECRET_VALEUR.search(valeur):
            return [True]
        if RE_JETON_CLE.search(cle) and valeur.strip().lower() not in ("bearer", "basic"):
            return [not RE_REF_VARIABLE.search(valeur)]
    return []


def _mcp_jetons(racine):
    """Des serveurs de .mcp.json qui portent un jeton : ceux dont tous les jetons sont des références ${VAR}.
    Un serveur sans aucun jeton n'est pas compté (rien à passer par variable) ; aucun serveur à jeton : total 0."""
    chemin = os.path.join(racine, ".mcp.json")
    if not os.path.isfile(chemin):
        return {"vrai": 0, "total": 1}
    try:
        texte = _lire(chemin)
        donnees = json.loads(texte)
    except (Illisible, ValueError) as e:
        raison = ".mcp.json illisible" if isinstance(e, Illisible) else ".mcp.json n'est pas du JSON valide"
        return {"vrai": 0, "total": 0, "illisibles": 1, "non_evalue": raison}
    serveurs = donnees.get("mcpServers") if isinstance(donnees, dict) else None
    if not isinstance(serveurs, dict) or not serveurs:
        return {"vrai": 0, "total": 1}
    par_serveur = [j for j in (_jetons_serveur(v) for v in serveurs.values()) if j]
    if not par_serveur:
        return {"vrai": 0, "total": 0, "non_applicable": "aucun serveur ne porte de jeton"}
    propres = sum(1 for j in par_serveur if not any(j))
    lieux = []
    for n, l in enumerate(texte.splitlines(), 1):
        if RE_SECRET_VALEUR.search(l) or any(
                RE_JETON_CLE.search(m.group(1)) and m.group(2).strip().lower() not in ("bearer", "basic")
                and not RE_REF_VARIABLE.search(m.group(2))
                for m in re.finditer(r'"([^"]+)"\s*:\s*"([^"]*)"', l)):
            lieux.append(f".mcp.json:{n}")
    return {"vrai": propres, "total": len(par_serveur), "nombre": len(par_serveur) - propres, "emplacements": lieux}


def _claude_md_decoupe(racine, regles):
    """Découpage d'un gros CLAUDE.md en .claude/rules/. Pas gros (repère : 200 lignes, de la documentation, pas du
    critère) = rien à découper : total 0, jamais un point acquis. Gros : acquis si au moins 2 fichiers de règles."""
    chemin = os.path.join(racine, "CLAUDE.md")
    if not os.path.isfile(chemin):
        return {"vrai": 0, "total": 1}
    try:
        lignes = len(_lire(chemin).splitlines())
    except Illisible:
        return {"vrai": 0, "total": 0, "illisibles": 1, "non_evalue": "CLAUDE.md illisible"}
    if lignes <= GROS_CLAUDE_MD:
        return {"vrai": 0, "total": 0, "lignes": lignes, "regles": len(regles),
                "non_applicable": f"CLAUDE.md de {lignes} lignes, pas gros (repère {GROS_CLAUDE_MD} lignes, de la documentation, pas du critère) : rien à découper"}
    return {"vrai": int(len(regles) >= 2), "total": 1, "lignes": lignes, "regles": len(regles)}


def _index_git(racine):
    """Chemins suivis par git, lus dans .git/index (format 2 ou 3) sans lancer git. None + raison si illisible."""
    chemin = os.path.join(racine, ".git", "index")
    if not os.path.isdir(os.path.join(racine, ".git")):
        return None, "pas de dépôt git lisible (dossier .git absent)"
    if not os.path.isfile(chemin):
        return set(), None  # dépôt sans index : rien n'est suivi
    try:
        with open(chemin, "rb") as f:
            b = f.read()
    except OSError:
        return None, ".git/index illisible"
    if b[:4] != b"DIRC" or len(b) < 12:
        return None, ".git/index n'est pas un index git"
    version, nb = int.from_bytes(b[4:8], "big"), int.from_bytes(b[8:12], "big")
    if version not in (2, 3):
        return None, f"index git de version {version} non lu"
    chemins, pos = set(), 12
    for _ in range(nb):
        if pos + 62 > len(b):
            return None, ".git/index tronqué"
        flags = int.from_bytes(b[pos + 60:pos + 62], "big")
        debut = pos + 62 + (2 if version == 3 and flags & 0x4000 else 0)
        fin = b.find(b"\0", debut)
        if fin < 0:
            return None, ".git/index tronqué"
        if not flags & 0x3000:  # étape 0 seulement (hors conflit de fusion)
            chemins.add(b[debut:fin].decode("utf-8", "replace"))
        pos += ((fin - pos) + 8) // 8 * 8
    return chemins, None


def _commandes_suivies(racine):
    """Fichiers de .claude/commands/ du projet, et parmi eux ceux que le dépôt suit (versionnés, donc partagés)."""
    base = os.path.join(racine, ".claude", "commands")
    presents = []
    for dossier, dirs, noms in os.walk(base):
        dirs[:] = sorted(dirs)
        presents += [os.path.relpath(os.path.join(dossier, n), racine).replace(os.sep, "/") for n in sorted(noms) if n.endswith(".md")]
    if not presents:
        return {"vrai": 0, "total": 0}
    suivis, raison = _index_git(racine)
    if suivis is None:
        return {"vrai": 0, "total": 0, "illisibles": 1, "non_evalue": raison}
    return {"vrai": sum(1 for c in presents if c in suivis), "total": len(presents)}


def _fichiers_ci(racine):
    gh = [os.path.join(racine, ".github", "workflows", n) for n in _noms(os.path.join(racine, ".github", "workflows"))
          if n.endswith((".yml", ".yaml"))]
    gl = [os.path.join(racine, n) for n in (".gitlab-ci.yml",) if os.path.isfile(os.path.join(racine, n))]
    return sorted(gh + gl)


def _noms(d):
    return sorted(n for n in os.listdir(d) if os.path.isfile(os.path.join(d, n))) if os.path.isdir(d) else []


def _appels_claude(texte):
    """Appels de claude (en commande) d'un fichier CI : la suite d'options de chaque appel, commentaires et
    sous-commandes (mcp, --version…) exclus, lignes continuées par « \\ » recollées."""
    lignes = [l for l in re.sub(r"\\\n\s*", " ", texte).splitlines() if not l.lstrip().startswith("#")]
    appels = []
    for l in lignes:
        for segment in re.split(r"&&|\|\||;|\|", l):
            m = RE_CLAUDE_APPEL.search(segment)
            if m and not RE_CLAUDE_AUTRE.match(m.group(2).strip()):
                appels.append(m.group(2).strip())
    return appels


def _ci(racine, test):
    """Des fichiers CI qui appellent claude : ceux dont `test(texte, appels)` est vrai."""
    chemins, vrai, total, illisibles = _fichiers_ci(racine), 0, 0, 0
    for c in chemins:
        try:
            texte = _lire(c)
        except Illisible:
            illisibles += 1
            continue
        appels = _appels_claude(texte)
        if appels:
            total += 1
            vrai += bool(test(texte, appels))
    m = {"vrai": vrai, "total": total}
    if illisibles:
        m.update(illisibles=illisibles, non_evalue=f"{illisibles} fichier(s) de workflow illisible(s) : le compte serait faux")
    return m


def releve_projet(racine):
    """Mesures d'une racine de projet. Racine illisible ou absente : ValueError (jamais un zéro)."""
    try:
        os.listdir(racine)
    except OSError:
        raise ValueError("racine du projet illisible ou absente")
    agents = _fichiers(racine, (".claude", "agents"), "*.md")
    claude = [os.path.join(racine, "CLAUDE.md")] if os.path.isfile(os.path.join(racine, "CLAUDE.md")) else []
    skills = _skills(racine)
    regles = _fichiers(racine, (".claude", "rules"), "*.md")
    restreint = lambda t: (lambda v: _utile(v) and v.strip("'\" ") not in ("*", "[*]", '["*"]'))(_entete(t).get("allowed-tools", ""))
    outils = lambda t: (lambda v: _utile(v) and v.strip("'\" ") != "*")(_entete(t).get("tools", ""))
    injection = _compte(claude + regles, _regle_injection)
    injection.update(vrai=int(injection["vrai"] > 0), total=1)  # une règle suffit, dans n'importe quel texte
    noms_sensibles = _fichiers_secrets(racine)
    m = {
        "projet_skills_outils_restreints": _compte(skills, restreint),
        "projet_skills_declencheur": _compte(skills, lambda t: RE_DECLENCHEUR.search(_entete(t).get("description", ""))),
        "projet_claude_md_ecrit": _compte(claude, _claude_md_ecrit) if claude else {"vrai": 0, "total": 1},
        "projet_regles_par_chemin": _compte(regles, lambda t: _utile(_entete(t).get("paths", ""))),
        "projet_secrets_en_config": _secrets_config(racine),
        "projet_fichiers_secrets": noms_sensibles,
        "projet_regle_injection": injection,
        "projet_agents_modele": _compte(agents, lambda t: _utile(_entete(t).get("model", ""))),
        "projet_agents_outils": _compte(agents, outils),
        "projet_mcp_configure": _mcp(racine),
        "projet_evals_non_vide": _evals(racine),
        "projet_skills_argument_hint": _skills_argument_hint(skills),
        "projet_regles_glob_recursif": _regles_glob_recursif(regles),
        "projet_mcp_jetons_par_variable": _mcp_jetons(racine),
        "projet_claude_md_decoupe": _claude_md_decoupe(racine, regles),
        "projet_commandes_suivies": _commandes_suivies(racine),
        "projet_ci_claude_p": _ci(racine, lambda t, a: all(RE_OPTION_P.search(x) for x in a)),
        "projet_ci_sortie_json": _ci(racine, lambda t, a: any(RE_SORTIE_JSON.search(x) and RE_SCHEMA.search(x) for x in a)
                                     and bool(RE_PUBLIE.search(t))),
    }
    return {"mesures": m}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    try:
        print(json.dumps(releve_projet(sys.argv[1]), ensure_ascii=False, indent=2))
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        sys.exit(2)
