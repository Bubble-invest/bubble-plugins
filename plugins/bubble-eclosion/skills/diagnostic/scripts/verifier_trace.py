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
SEMAINE = re.compile(r"^[0-9]{4}-W[0-9]{2}$")


def charger_schema():
    with open(SCHEMA, encoding="utf-8") as f:
        return json.load(f)["champs"]


def charger_lignes_v2():
    with open(SCHEMA, encoding="utf-8") as f:
        return json.load(f)["lignes_v2"]


def _coherence_v2(obj):
    """Règles croisées des lignes v2 (champs déjà validés un par un)."""
    pb = []
    if obj["reussies"] + obj["echouees"] + obj["manquees"] != obj["prevues"]:
        if not (obj.get("resultat") == "registre_illisible" and obj["prevues"] == 0):
            pb.append("les compteurs ne s'additionnent pas")
    if obj["type"] == "releve_hebdo_resume":
        r = obj["resultat"]
        if obj["prevues"] > 0 and obj["routines_enregistrees"] == 0:
            pb.append("routines enregistrées et exécutions prévues incohérentes")
        if r == "rien_de_prevu" and (obj["prevues"] or not obj["routines_enregistrees"]):
            pb.append("« rien de prévu » refusé : il faut un registre lu avec au moins une routine, et aucun passage prévu")
        if r == "registre_illisible" and any(obj[k] for k in ("routines_enregistrees", "prevues", "reussies", "echouees", "manquees", "limites_usage")):
            pb.append("registre illisible : les compteurs doivent être à 0")
        if r == "tout_reussi" and (obj["echouees"] or obj["manquees"] or not obj["prevues"]):
            pb.append("« tout réussi » refusé : échecs, manques ou rien de prévu")
        if r == "echecs" and not obj["echouees"]:
            pb.append("résultat « echecs » sans échec compté")
        if r == "routines_manquees" and not obj["manquees"]:
            pb.append("résultat « routines_manquees » sans manque compté")
        if obj["limites_usage"] > obj["echouees"] + obj["manquees"]:
            pb.append("plus de limites d'usage que d'échecs et de manques")
    if obj["type"] == "releve_hebdo_routine":
        defaut = obj["echouees"] + obj["manquees"]
        if (obj["cause"] == "aucune") != (defaut == 0):
            pb.append("cause incohérente avec les échecs et manques comptés")
        if (obj["etape_echec"] == "sans_echec") != (obj["echouees"] == 0):
            pb.append("étape d'échec incohérente avec les échecs comptés")
    return pb


def verifier_ligne(texte, champs=None):
    try:
        obj = json.loads(texte)
    except ValueError:
        return ["la ligne n'est pas du JSON"]
    if not isinstance(obj, dict):
        return ["la ligne doit être un objet"]
    v2 = False
    if champs is None:
        if "type" in obj:
            lignes = charger_lignes_v2()
            if not isinstance(obj["type"], str) or obj["type"] not in lignes:
                return ["valeur refusée pour type"]
            champs, v2 = lignes[obj["type"]], True
        else:
            champs = charger_schema()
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
        elif t == "semaine":
            ok = isinstance(v, str) and bool(SEMAINE.match(v)) and 1 <= int(v[-2:]) <= 53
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
    if v2 and not pb:
        pb += _coherence_v2(obj)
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
