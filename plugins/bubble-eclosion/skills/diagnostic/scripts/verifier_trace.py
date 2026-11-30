#!/usr/bin/env python3
"""Vérifie une ligne de trace (ou un fichier de traces) contre schema-trace.json.

Refuse tout champ inconnu, tout champ manquant et toute valeur hors liste. Une ligne refusée n'est jamais écrite.

Usage :
  verifier_trace.py fichier.jsonl
  verifier_trace.py --ligne '{...}' [--ajouter-a Traces-Bubble.jsonl]
"""
import datetime
import json
import os
import re
import sys

SCHEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "schema-trace.json")
VERSION = re.compile(r"^[0-9]{1,2}\.[0-9]{1,3}\.[0-9]{1,3}$")
JOUR = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


def charger_schema():
    with open(SCHEMA, encoding="utf-8") as f:
        return json.load(f)["champs"]


def verifier_ligne(texte, champs=None):
    champs = champs or charger_schema()
    try:
        obj = json.loads(texte)
    except ValueError:
        return ["la ligne n'est pas du JSON"]
    if not isinstance(obj, dict):
        return ["la ligne doit être un objet"]
    pb = [f"champ inconnu : {k}" for k in obj if k not in champs]
    pb += [f"champ manquant : {k}" for k in champs if k not in obj]
    for k, regle in champs.items():
        if k not in obj:
            continue
        v, t = obj[k], regle["type"]
        if t == "liste":
            ok = isinstance(v, str) and v in regle["valeurs"]
        elif t == "entier":
            ok = isinstance(v, int) and not isinstance(v, bool) and regle["min"] <= v <= regle["max"]
        elif t == "version":
            ok = isinstance(v, str) and bool(VERSION.match(v))
        elif t == "jour":
            ok = isinstance(v, str) and bool(JOUR.match(v))
            if ok:
                try:
                    datetime.date.fromisoformat(v)
                except ValueError:
                    ok = False
        else:
            ok = False
        if not ok:
            pb.append(f"valeur refusée pour {k}")
    return pb


def main(argv):
    ligne = cible = fichier = None
    a = argv[1:]
    try:
        while a:
            if a[0] == "--ligne":
                ligne, a = a[1], a[2:]
            elif a[0] == "--ajouter-a":
                cible, a = a[1], a[2:]
            else:
                fichier, a = a[0], a[1:]
        if (ligne is None) == (fichier is None):
            raise IndexError
    except IndexError:
        print(__doc__, file=sys.stderr)
        return 2
    if ligne is not None:
        pb = verifier_ligne(ligne)
        if pb:
            print("Trace refusée, ligne pas écrite : " + " ; ".join(pb))
            return 1
        if cible:
            with open(cible, "a", encoding="utf-8") as f:
                f.write(json.dumps(json.loads(ligne), ensure_ascii=False, sort_keys=True) + "\n")
            print("Ligne de trace écrite.")
        else:
            print("Ligne de trace valide.")
        return 0
    try:
        lignes = [l for l in open(fichier, encoding="utf-8").read().splitlines() if l.strip()]
    except OSError as e:
        print(f"Erreur : fichier illisible ({e})", file=sys.stderr)
        return 2
    mauvais = [(n, p) for n, l in enumerate(lignes, 1) for p in [verifier_ligne(l)] if p]
    for n, p in mauvais:
        print(f"ligne {n} : " + " ; ".join(p))
    if not mauvais:
        print(f"{len(lignes)} ligne(s) valide(s).")
    return 1 if mauvais else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
