#!/usr/bin/env python3
"""Contrôle l'anonymat d'un fichier de traces (Traces-Bubble.jsonl), en lecture seule (bibliothèque standard seulement).

Une ligne de trace ne contient que des listes fermées et des nombres bornés (references/schema-trace.json). Le programme
dit quelles lignes ne le respectent pas, par numéro de ligne et par type de problème. Il ne recopie jamais le contenu
d'une ligne refusée, et il n'écrit rien.

Usage : verifier_anonymat.py FICHIER
Codes : 0 toutes les lignes conformes ; 1 au moins une ligne refusée ; 2 fichier illisible.
"""
import json
import os
import re
import sys

SCHEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "schema-trace.json")
VERSION = re.compile(r"^[0-9]{1,2}\.[0-9]{1,3}\.[0-9]{1,3}$")
JOUR = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
SEMAINE = re.compile(r"^[0-9]{4}-W[0-9]{2}$")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
CHIFFRES = re.compile(r"\d[\d  .,]*\s?(?:€|euros?\b|EUR\b)|(?<!\d)(?:\+?\d{2}[ .]?|0)\d(?:[ .]?\d{2}){4}(?!\d)", re.I)


def _valeur_ok(v, regle):
    t = regle["type"]
    if t == "liste":
        return isinstance(v, str) and v in regle["valeurs"]
    if t == "entier":
        return isinstance(v, int) and not isinstance(v, bool) and regle["min"] <= v <= regle["max"]
    if t == "version":
        return isinstance(v, str) and bool(VERSION.match(v))
    if t == "semaine":
        return isinstance(v, str) and bool(SEMAINE.match(v)) and 1 <= int(v[-2:]) <= 53
    if t == "jour":
        return isinstance(v, str) and bool(JOUR.match(v))
    return False


def problemes(texte, schema):
    """Types de problèmes d'une ligne, sans aucun extrait de la ligne."""
    try:
        obj = json.loads(texte)
    except ValueError:
        return ["la ligne n'est pas du JSON"]
    if not isinstance(obj, dict):
        return ["la ligne n'est pas un objet"]
    champs = schema["champs"]
    if "type" in obj:
        lignes = schema["lignes_v2"]
        if not isinstance(obj["type"], str) or obj["type"] not in lignes:
            return ["type de ligne inconnu"]
        champs = lignes[obj["type"]]
    pb = []
    if any(k not in champs for k in obj):
        pb.append("champ inconnu")
    if any(k not in obj for k in champs):
        pb.append("champ manquant")
    if any(k in champs and not _valeur_ok(v, champs[k]) for k, v in obj.items()):
        pb.append("valeur hors liste ou texte libre")
    if any(isinstance(v, str) and (EMAIL.search(v) or CHIFFRES.search(v)) for v in obj.values()):
        pb.append("contenu nominatif ou montant")
    return pb


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        with open(SCHEMA, encoding="utf-8") as f:
            schema = json.load(f)
        with open(argv[1], encoding="utf-8") as f:
            lignes = [(n, l) for n, l in enumerate(f.read().splitlines(), 1) if l.strip()]
    except (OSError, ValueError) as e:
        print(f"Erreur : fichier illisible ({type(e).__name__})", file=sys.stderr)
        return 2
    mauvais = [(n, problemes(l, schema)) for n, l in lignes]
    mauvais = [(n, p) for n, p in mauvais if p]
    for n, p in mauvais:
        print(f"ligne {n} : " + " ; ".join(p))
    if not mauvais:
        print(f"{len(lignes)} ligne(s) conforme(s).")
    return 1 if mauvais else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
