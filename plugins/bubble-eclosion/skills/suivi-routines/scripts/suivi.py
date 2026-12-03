#!/usr/bin/env python3
"""Suivi des routines (lecture seule, sans réseau, bibliothèque standard).

Usage : suivi.py CHEMIN [AAAA-MM-JJ]
Lit `03 - Routines/Registre des routines.md` et `03 - Routines/Comptes rendus de la semaine.md`.
Le verdict d'une routine est celui de sa DERNIÈRE ligne de compte rendu, jamais le mot « terminé ».
Sorties : 0 = lu, rien à signaler ; 1 = constats ; 2 = registre illisible (jamais « tout va bien »).
Rien n'est écrit. Une ligne qui n'a pas la forme d'un compte rendu est ignorée, jamais suivie.
"""
import os
import re
import sys
import unicodedata
from datetime import date

DOSSIER = "03 - Routines"
REGISTRE = "Registre des routines.md"
COMPTES = "Comptes rendus de la semaine.md"
REUSSI = {"fait"}
ECHEC = {"échec", "echec", "échoué", "manqué", "erreur"}


def _nfc(s):
    return unicodedata.normalize("NFC", s)


def _lire(chemin, nom):
    d = os.path.join(chemin, DOSSIER)
    try:
        noms = {_nfc(n): n for n in os.listdir(d)}
        with open(os.path.join(d, noms[_nfc(nom)]), encoding="utf-8") as f:
            return f.read().splitlines()
    except (OSError, KeyError):
        return None


def lire_registre(lignes):
    """Liste de dicts, ou None si aucun tableau lisible."""
    out = []
    for l in lignes or []:
        if not l.startswith("|"):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if c[0] == "Routine" or set("".join(c)) <= set("-: ") or len(c) < 6:
            continue
        out.append({"nom": c[0], "jour": c[1], "heure": c[2], "dernier": c[3], "resultat": c[4]})
    return out or None


def lire_comptes(lignes):
    """Dict rang -> liste de (date, verdict) ; compte aussi les lignes ignorées."""
    par, ignorees = {}, 0
    for l in lignes or []:
        m = re.match(r"routine (\d+) \| (\d{4}-\d{2}-\d{2}) \| ([^|]+?)(?: \||$)", l.strip())
        if not m:
            if l.strip():
                ignorees += 1
            continue
        par.setdefault(int(m.group(1)), []).append((m.group(2), _nfc(m.group(3).strip().lower())))
    return par, ignorees


def attendu_par_semaine(jour):
    j = _nfc(jour.lower())
    if "du lundi au vendredi" in j:
        return 5
    if "tous les jours" in j:
        return 7
    if re.search(r"\b(lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche|hebdomadaire)\b", j):
        return 1
    return None


def limite_jours(attendu):
    return {5: 4, 7: 2, 1: 8}.get(attendu)


def analyser(registre, comptes, aujourdhui):
    constats = []
    vus = {}
    for i, r in enumerate(registre, 1):
        vus.setdefault(_nfc(r["nom"].lower()), []).append(i)
    for nom, rangs in vus.items():
        if len(rangs) > 1:
            constats.append("deux horaires pour une routine : rangs " + ", ".join(map(str, rangs)))
    for i, r in enumerate(registre, 1):
        lignes = sorted(comptes.get(i, []))
        att = attendu_par_semaine(r["jour"])
        if lignes:
            d, v = lignes[-1]
            if v in ECHEC:
                constats.append(f"échec : routine {i}, dernier verdict « {v} » le {d}")
            elif v not in REUSSI:
                constats.append(f"verdict non reconnu : routine {i}, « {v} » le {d} (ni fait ni échec : non compté comme réussi)")
            elif _nfc(r["resultat"].lower()) in ECHEC:
                constats.append(f"le registre dit « {r['resultat']} » mais le dernier compte rendu dit « fait » : routine {i}")
            if att and len({x[0] for x in lignes}) > att:
                constats.append(f"plus souvent que prévu : routine {i}, {len({x[0] for x in lignes})} passages pour {att} attendus")
            dernier = d
        else:
            dernier = r["dernier"]
            if _nfc(r["resultat"].lower()) in ECHEC:
                constats.append(f"échec : routine {i}, le registre dit « {r['resultat']} »")
        lim = limite_jours(att)
        try:
            ecart = (aujourdhui - date.fromisoformat(dernier)).days
        except ValueError:
            constats.append(f"non lu : routine {i}, date du dernier passage illisible")
            continue
        if lim and ecart > lim:
            constats.append(f"attend trop longtemps : routine {i}, dernier passage le {dernier} ({ecart} jours)")
    return constats


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    try:
        aujourdhui = date.fromisoformat(argv[1]) if len(argv) > 1 else date.today()
    except ValueError:
        print("Date illisible : AAAA-MM-JJ attendu.")
        return 2
    registre = lire_registre(_lire(argv[0], REGISTRE))
    if registre is None:
        print("non lu : registre introuvable ou illisible ; aucune conclusion sur les routines.")
        return 2
    comptes, ignorees = lire_comptes(_lire(argv[0], COMPTES))
    constats = analyser(registre, comptes, aujourdhui)
    print(f"lu : {len(registre)} routines, {sum(len(v) for v in comptes.values())} lignes de compte rendu, {ignorees} ligne(s) ignorée(s)")
    if not comptes:
        print("non lu : aucun compte rendu ; le dernier passage vient du registre seul.")
    for c in constats:
        print(c)
    if ignorees:
        print("lignes ignorées : une ligne qui n'a pas la forme d'un compte rendu n'est ni suivie ni recopiée.")
    if not constats:
        print("Rien à signaler dans ce qui a été lu.")
    return 1 if constats else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
