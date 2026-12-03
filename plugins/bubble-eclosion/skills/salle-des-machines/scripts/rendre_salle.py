#!/usr/bin/env python3
"""Rend la page « 00 - Salle des machines » en une page HTML (lecture seule, sans réseau, sans script).

Usage : rendre_salle.py CHEMIN [--date AAAA-MM-JJ]   (le HTML sort sur la sortie standard ; le programme n'écrit aucun fichier)
Deux parties viennent des traces : « Processus » (tableau « 1. Cartographie des processus » du dernier Diagnostic) et
« Usage dans le temps » (Traces-Bubble.jsonl : des comptes par semaine, jamais le contenu d'une ligne).
La page n'ajoute rien aux fichiers du dossier : chaque ligne garde sa source ; une source absente devient une lacune.
Sorties : 0 = rendu ; 2 = dossier d'échange ou page absents.
"""
import datetime
import html
import json
import os
import re
import sys
import unicodedata

SALLE = "00 - Salle des machines.md"
FIL = "00 - Fil Bubble ↔ Claude.md"
REGISTRE = "03 - Routines/Registre des routines.md"
TRACES = "03 - Routines/Traces-Bubble.jsonl"
DIAGS = "07 - Diagnostics et audits"
SEMAINES = 8
SKILLS_CONNUES = ("diagnostic", "audit", "releve-hebdo")
SEMAINE = re.compile(r"^([0-9]{4})-W([0-9]{2})$")


class _Illisible(list):
    """Fichier présent mais pas en UTF-8 : lu comme vide, et signalé par ceux qui en ont besoin."""


ILLISIBLE = _Illisible()


def _nfc(s):
    return unicodedata.normalize("NFC", s)


def _existe(chemin, rel):
    cur = chemin
    for part in rel.split("/"):
        try:
            noms = {_nfc(n): n for n in os.listdir(cur)}
        except OSError:
            return False
        if _nfc(part) not in noms:
            return False
        cur = os.path.join(cur, noms[_nfc(part)])
    return True


def _lire(chemin, rel):
    cur = chemin
    for part in rel.split("/"):
        try:
            noms = {_nfc(n): n for n in os.listdir(cur)}
            cur = os.path.join(cur, noms[_nfc(part)])
        except (OSError, KeyError):
            return None
    try:
        return open(cur, encoding="utf-8").read().splitlines()
    except UnicodeDecodeError:
        return ILLISIBLE
    except OSError:
        return None


def lire_page(lignes):
    sections, cur = [], None
    for l in lignes:
        if l.startswith("## "):
            cur = (l[3:].strip(), [])
            sections.append(cur)
        elif cur and l.startswith("|"):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(c) == 3 and c[0] != "Élément" and not set("".join(c)) <= set("-: "):
                cur[1].append(c)
    return sections


def noms_registre(chemin):
    """Noms des routines dans l'ordre du registre : le rang d'une trace est la position dans cette liste (1 = première)."""
    out = []
    for l in _lire(chemin, REGISTRE) or []:
        c = _cellules(l)
        if l.startswith("|") and len(c) >= 6 and c[0] != "Routine" and not set("".join(c)) <= set("-: "):
            out.append(c[0])
    return out


def dernier_passage(chemin):
    out = {}
    for l in _lire(chemin, REGISTRE) or []:
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if l.startswith("|") and len(c) >= 6 and c[0] != "Routine" and not set("".join(c)) <= set("-: "):
            out[_nfc(c[0].lower())] = f"{c[3]} : {c[4]}"
    return out


def _lister(chemin, rel):
    cur = chemin
    for part in rel.split("/"):
        try:
            noms = {_nfc(n): n for n in os.listdir(cur)}
            cur = os.path.join(cur, noms[_nfc(part)])
        except (OSError, KeyError):
            return []
    try:
        return sorted(_nfc(n) for n in os.listdir(cur))
    except OSError:
        return []


def _cellules(l):
    return [x.strip() for x in l.strip().strip("|").split("|")]


def lire_processus(chemin):
    """Étapes du tableau « 1. Cartographie des processus » du dernier Diagnostic : (processus, étape, texte de recherche)."""
    noms = [n for n in _lister(chemin, DIAGS) if n.startswith("Diagnostic - ") and n.endswith(".md")]
    if not noms:
        return None, []
    nom = max(noms, key=lambda n: ((re.search(r"([0-9]{4}-[0-9]{2}-[0-9]{2})\.md$", n) or [None, ""])[1], n))
    steps, dans, proc, cols = [], False, "", None
    for l in _lire(chemin, DIAGS + "/" + nom) or []:
        if l.startswith("## "):
            dans = l[3:].strip().startswith("1.")
            continue
        if not dans:
            continue
        if l.startswith("### "):
            proc = l[4:].strip()
        elif l.startswith("|"):
            c = _cellules(l)
            if "Étape" in c:
                cols = c
            elif cols and len(c) == len(cols) and not set("".join(c)) <= set("-: "):
                d = dict(zip(cols, c))
                steps.append((proc, d["Étape"], " ".join(d.get(k, "") for k in ("Étape", "Outil", "Document"))))
    return nom, steps


def _semaine_iso(y, w):
    """(année, semaine) si cette semaine existe dans le calendrier ISO (et reste dans une plage sûre), sinon None."""
    try:
        if y < 1900:
            return None
        datetime.date.fromisocalendar(y, w, 1)
    except (ValueError, OverflowError):
        return None
    return (y, w)


def _semaine_de(jour):
    try:
        y, w, _ = datetime.date.fromisoformat(jour).isocalendar()
    except (TypeError, ValueError):
        return None
    return (y, w)


def lire_traces(chemin, aujourdhui):
    """Comptes seulement : (par skill/routine -> {semaine: n}, lignes illisibles). Aucun autre champ n'est gardé."""
    lignes = _lire(chemin, TRACES)
    if lignes is None:
        return None
    if lignes is ILLISIBLE:
        return "illisible"
    comptes, mauvaises, doublons, futures, vues = {}, 0, 0, 0, set()
    limite = (aujourdhui + datetime.timedelta(days=7)).isocalendar()[:2]
    for l in lignes:
        if not l.strip():
            continue
        try:
            o = json.loads(l)
        except (ValueError, RecursionError):
            o = None
        cle = sem = n = None
        if isinstance(o, dict):
            t = o.get("type")
            m = SEMAINE.match(o["semaine"]) if isinstance(o.get("semaine"), str) else None
            if t is None and isinstance(o.get("skill"), str):
                sem = _semaine_de(o.get("date"))
                cle, n = ("skill", o["skill"] if o["skill"] in SKILLS_CONNUES else "autre"), 1
            elif t == "releve_hebdo_resume" and m:
                sem, cle, n = _semaine_iso(int(m[1]), int(m[2])), ("skill", "releve-hebdo"), 1
            elif t == "releve_hebdo_routine" and m and type(o.get("rang")) is int and type(o.get("prevues")) is int \
                    and 1 <= o["rang"] <= 99 and 0 <= o["prevues"] <= 999:
                sem, cle, n = _semaine_iso(int(m[1]), int(m[2])), ("routine", o["rang"]), o["prevues"]
        if cle is None or sem is None:
            mauvaises += 1
            continue
        if sem > tuple(limite):
            futures += 1
            continue
        if cle[0] == "routine" or cle[1] == "releve-hebdo":
            if (cle, sem) in vues:
                doublons += 1
                continue
            vues.add((cle, sem))
        comptes.setdefault(cle, {})
        comptes[cle][sem] = comptes[cle].get(sem, 0) + n
    return comptes, mauvaises, doublons, futures


def _fenetre(comptes):
    toutes = [s for v in comptes.values() for s in v]
    if not toutes:
        return []
    y, w = max(toutes)
    lundi = datetime.date.fromisocalendar(y, w, 1)
    sem = []
    for i in range(SEMAINES - 1, -1, -1):
        a = (lundi - datetime.timedelta(weeks=i)).isocalendar()
        sem.append((a[0], a[1]))
    return sem


def _svg(semaines, totaux):
    top = max(totaux) or 1
    bars = "".join(
        f"<rect x='{i * 40 + 4}' y='{60 - round(50 * t / top)}' width='32' height='{round(50 * t / top)}' fill='#4a7'/>"
        f"<text x='{i * 40 + 20}' y='72' font-size='8' text-anchor='middle'>{s[1]:02d}</text>"
        for i, (s, t) in enumerate(zip(semaines, totaux)))
    return (f"<svg width='{SEMAINES * 40}' height='76' role='img' "
            f"aria-label='Usages de skills par semaine'>{bars}</svg>")


def rendre_processus(chemin, sections, lacunes):
    e = html.escape
    nom, steps = lire_processus(chemin)
    if nom is None:
        lacunes.append("Processus : aucun Diagnostic dans « 07 - Diagnostics et audits »")
        return "<section><h2>Processus</h2><p>Aucun Diagnostic dans « 07 - Diagnostics et audits » : nous n'avons pas de processus à montrer.</p></section>"
    if not steps:
        lacunes.append(f"Processus : le tableau « 1. Cartographie des processus » est vide ou absent ({DIAGS}/{nom})")
        return f"<section><h2>Processus</h2><p>Aucune étape lue dans {e(nom)}.</p></section>"
    noms = [(_nfc(t.lower()), f"{'Skill' if titre == 'Skills' else 'Routine'} : {r[0]}")
            for titre, l in sections if titre in ("Skills", "Routines") for r in l for t in [r[0]]]
    rows = []
    for proc, etape, texte in steps:
        trouve = [lib for cle, lib in noms if len(cle) >= 3 and re.search(r"(?<!\w)" + re.escape(cle) + r"(?!\w)", _nfc(texte.lower()))]
        lien = " ; ".join(trouve) or "non relié"
        if not trouve:
            lacunes.append(f"Processus : l'étape « {etape} » n'est reliée à aucune skill ni routine")
        rows.append(f"<tr><td>{e(proc)}</td><td>{e(etape)}</td><td>{e(lien)}</td><td>{e(DIAGS + '/' + nom)}</td></tr>")
    return ("<section><h2>Processus</h2><table><tr><th>Processus</th><th>Étape</th><th>Traitée par</th><th>Source</th></tr>"
            + "".join(rows) + "</table></section>")


def rendre_usage(chemin, lacunes, aujourdhui):
    e = html.escape
    lu = lire_traces(chemin, aujourdhui)
    if lu == "illisible":
        lacunes.append(f"Usage dans le temps : fichier de traces illisible, pas en UTF-8 ({TRACES})")
        return f"<section><h2>Usage dans le temps</h2><p>Le fichier de traces ({e(TRACES)}) est illisible : nous n'avons rien à compter.</p></section>"
    if lu is None:
        lacunes.append(f"Usage dans le temps : fichier de traces absent ({TRACES})")
        return f"<section><h2>Usage dans le temps</h2><p>Aucun fichier de traces ({e(TRACES)}) : nous n'avons rien à compter.</p></section>"
    comptes, mauvaises, doublons, futures = lu
    if doublons:
        lacunes.append(f"Usage dans le temps : {doublons} ligne hebdomadaire en double ignorée, la première est gardée ({TRACES})")
    if futures:
        lacunes.append(f"Usage dans le temps : {futures} ligne datée dans le futur ignorée ({TRACES})")
    if mauvaises:
        lacunes.append(f"Usage dans le temps : {mauvaises} ligne de trace illisible ignorée ({TRACES})")
    registre = noms_registre(chemin)
    semaines = _fenetre(comptes)
    if not semaines:
        return "<section><h2>Usage dans le temps</h2><p>Le fichier de traces ne contient aucune ligne lisible.</p></section>"
    cles = sorted(comptes, key=lambda k: (k[0] != "skill", k[1] == "autre", str(k[1]).zfill(3)))
    tete = "".join(f"<th>{y}-W{w:02d}</th>" for y, w in semaines)
    rows, totaux = [], [0] * SEMAINES
    for cle in cles:
        vals = [comptes[cle].get(s, 0) for s in semaines]
        if cle[0] == "skill":
            totaux = [a + b for a, b in zip(totaux, vals)]
        if cle[0] == "skill":
            nom = cle[1]
        elif cle[1] <= len(registre):
            nom = registre[cle[1] - 1]
        else:
            nom = f"Routine n° {cle[1]} (absente du registre)"
            lacunes.append(f"Usage dans le temps : la routine n° {cle[1]} des traces est absente du registre ({REGISTRE})")
        rows.append(f"<tr><td>{e(nom)}</td>{''.join(f'<td>{v}</td>' for v in vals)}<td>{e(TRACES)}</td></tr>")
    plus = sum(n for v in comptes.values() for s, n in v.items() if s < semaines[0])
    note = "<p>Comptes seulement : une skill = un usage, une routine (nommée d'après le registre) = ses passages prévus.</p>"
    if plus:
        note += f"<p>Des lignes plus anciennes que {SEMAINES} semaines ne sont pas affichées.</p>"
    return (f"<section><h2>Usage dans le temps</h2>{note}<table><tr><th>Élément</th>{tete}<th>Source</th></tr>"
            + "".join(rows) + "</table>" + _svg(semaines, totaux) + "</section>")


def rendre(chemin, sections, aujourdhui=None):
    aujourdhui = aujourdhui or datetime.date.today()
    e = html.escape
    passages = dernier_passage(chemin)
    lacunes, corps = [], []
    for titre, lignes in sections:
        if not lignes:
            lacunes.append(f"{titre} : rien n'est encore branché")
        rows = []
        for nom, statut, source in lignes:
            ok = _existe(chemin, source)
            if not ok:
                lacunes.append(f"{titre} : « {nom} », source absente ({source})")
            if statut == "en essai":
                lacunes.append(f"{titre} : « {nom} » est encore en essai")
            extra = passages.get(_nfc(nom.lower()), "") if titre == "Routines" else ""
            rows.append(f"<tr><td>{e(nom)}</td><td class='s-{e(statut.replace(' ', '-'))}'>{e(statut)}</td>"
                        f"<td>{e(source)}{'' if ok else ' (absente)'}</td><td>{e(extra)}</td></tr>")
        corps.append(f"<section><h2>{e(titre)}</h2><table><tr><th>Élément</th><th>Statut</th><th>Source</th>"
                     f"<th>Dernier passage</th></tr>{''.join(rows)}</table></section>")
    corps.append(rendre_processus(chemin, sections, lacunes))
    corps.append(rendre_usage(chemin, lacunes, aujourdhui))
    gaps = "".join(f"<li>{e(x)}</li>" for x in lacunes) or "<li>Aucune lacune dans ce qui a été lu.</li>"
    return ("<!doctype html><html lang='fr'><head><meta charset='utf-8'><title>Salle des machines</title>"
            "<style>body{font-family:sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}"
            "table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:.3rem .5rem;text-align:left}"
            ".s-actif{background:#e3f3e3}.s-en-essai{background:#fff3cd}.s-déposé{background:#eee}</style></head><body>"
            "<h1>Salle des machines</h1><p>Vue en lecture seule. Les fichiers du dossier font foi, pas cette page.</p>"
            + "".join(corps) + f"<section><h2>Lacunes</h2><ul>{gaps}</ul></section></body></html>")


def main(argv):
    jour = None
    if "--date" in argv:  # pour les tests : la date du jour, AAAA-MM-JJ, avant ou après le chemin
        i = argv.index("--date")
        try:
            jour = datetime.date.fromisoformat(argv[i + 1])
        except (IndexError, ValueError):
            return 2
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 1 or not _existe(argv[0], FIL) or not _existe(argv[0], SALLE):
        print("Ce n'est pas le dossier d'échange, ou la page « 00 - Salle des machines » est absente.", file=sys.stderr)
        return 2
    print(rendre(argv[0], lire_page(_lire(argv[0], SALLE)), jour))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
