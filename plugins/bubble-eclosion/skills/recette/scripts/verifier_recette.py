#!/usr/bin/env python3
"""Recette : lit les jalons, la page Salle des machines et les pièces importées (lecture seule, sans réseau).

Usage : verifier_recette.py CHEMIN
Sorties : 0 = rien à signaler ; 1 = constats ; 2 = jalons absents (aucune recette, aucun mémo) ou dossier inconnu.
Le programme liste les jalons et leur « Terminé quand », puis les lignes « Périmètre » et « Limites » de la même
section (modèle de fiche version 2) ; c'est l'agent qui lance chaque contrôle.
"""
import os
import re
import sys
import unicodedata

FICHE = "00 - Fiche client Bubble.md"
SALLE = "00 - Salle des machines.md"
FIL = "00 - Fil Bubble ↔ Claude.md"
IMPORTES = ["06 - Skills en service", "03 - Routines"]
SOURCE = re.compile(r"\s*\[source : [^\]]+\]\s*$")
PLUGIN = re.compile(r"bubble-(eclosion|audit|contact|evolution)|\$\{CLAUDE_(SKILL|PLUGIN)_DIR\}|\bplugins/|skills/(canal|parcours|diagnostic|audit)\b|verifier_\w+\.py|noter\.py")


def _nfc(s):
    return unicodedata.normalize("NFC", s)


def _trouver(dossier, nom):
    try:
        for n in os.listdir(dossier):
            if _nfc(n) == _nfc(nom):
                return os.path.join(dossier, n)
    except OSError:
        pass
    return None


def _section_jalons(chemin):
    p = _trouver(chemin, FICHE)
    if not p:
        return []
    sec, out = False, []
    with open(p, encoding="utf-8") as f:
        for l in f.read().splitlines():
            if l.startswith("## "):
                sec = _nfc(l[3:].strip()) == "Jalons de recette"
                continue
            if sec:
                out.append(SOURCE.sub("", l.strip()))
    return out


def jalons(chemin):
    out = []
    for l in _section_jalons(chemin):
        m = re.match(r"- (.+?) \| [Tt]erminé quand : (.+)$", l)
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
    return out or None


def perimetre_et_limites(chemin):
    out = []
    for l in _section_jalons(chemin):
        m = re.match(r"- (Périmètre|Limites) : (.+)$", l)
        if m:
            out.append((m.group(1).lower(), m.group(2).strip()))
    return out


def en_essai(chemin):
    p = _trouver(chemin, SALLE)
    out = []
    if p:
        for l in open(p, encoding="utf-8").read().splitlines():
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if l.startswith("|") and len(c) == 3 and c[1] == "en essai":
                out.append(c[0])
    return out


def pieces_liees(chemin):
    out = []
    for d in IMPORTES:
        base = _trouver(chemin, d)
        for racine, _, fichiers in os.walk(base) if base else []:
            for n in sorted(fichiers):
                if not n.endswith((".md", ".txt", ".json")):
                    continue
                try:
                    texte = open(os.path.join(racine, n), encoding="utf-8").read()
                except (OSError, UnicodeDecodeError):
                    continue
                if PLUGIN.search(texte):
                    out.append(os.path.relpath(os.path.join(racine, n), chemin))
    return out


def main(argv):
    if len(argv) != 1 or not os.path.isdir(argv[0]) or not _trouver(argv[0], FIL):
        print("Ce n'est pas le dossier d'échange : aucune recette.")
        return 2
    j = jalons(argv[0])
    if j is None:
        print("Jalons de recette absents : aucune recette, aucun mémo de clôture (ils sont posés par Bubble dans la fiche client).")
        return 2
    print(f"jalons : {len(j)}")
    for i, (t, q) in enumerate(j, 1):
        print(f"jalon {i} : {t} | Terminé quand : {q}")
    for cle, v in perimetre_et_limites(argv[0]):
        print(f"{cle} : {v}")
    pb = [f"laissé en essai : {x}" for x in en_essai(argv[0])]
    pb += [f"pièce qui nomme un fichier de l'extension : {x}" for x in pieces_liees(argv[0])]
    for x in pb:
        print(x)
    if not pb:
        print("Rien à signaler sur les pièces lues.")
    return 1 if pb else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
