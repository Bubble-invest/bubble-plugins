#!/usr/bin/env python3
"""Construit l'entrée de `noter.py matrice-cca` : les points `code` entiers, copiés par le programme.

Usage :
  construire_entree.py DOSSIER_PRATIQUES SECTEUR [DOSSIER_SKILLS --racine RACINE]   (stdin : points jugement, optionnel)

Étape 2 (`noter.py sources`) et étape 3 (`noter.py releve`) sont lancées ici, sur les mêmes fonctions que la skill :
le modèle ne recopie aucun point `code`. Un point `code` est le point de l'étape 2 tel quel (preuves, notation,
partage, domaine...), sans `score`. Les points `jugement` viennent de l'entrée standard, `{"note_par", "points":
[{"id", "score", "preuve", "type_preuve", "verdict_independant"?}]}` : le point source est repris en entier, seuls ces
champs saisis s'y ajoutent, et le domaine reste celui de la source. Sans relevé, le bloc `releve` est absent
(noter.py rend « non évalué : relevé absent »). Aucune écriture, aucun fichier de travail. Sortie : JSON sur stdout ;
en cas d'erreur, code 2, raison sur stderr, rien sur stdout."""
import copy
import importlib.util
import json
import os
import sys

NOTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "audit", "scripts", "noter.py")
SAISIS = ("score", "preuve", "type_preuve", "verdict_independant")


def _noter():
    spec = importlib.util.spec_from_file_location("noter_construire", NOTER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def est_code(p):
    n = p.get("notation") if isinstance(p.get("notation"), dict) else {}
    return n.get("type") == "code"  # with or without a `mesure`: the point is copied whole either way


def construire(sources, releve, jugement):
    if sources.get("refusees"):
        raise ValueError("source refusée : " + "; ".join(f"{r.get('id')} ({r.get('raison')})" for r in sources["refusees"]))
    source = {p["id"]: p for p in sources.get("points") or [] if p.get("domaine")}  # sans domaine : point client, pas de la matrice
    points = []
    for p in source.values():
        if est_code(p):
            entier = copy.deepcopy(p)
            entier.pop("score", None)
            points.append(entier)
    saisis = jugement.get("points") if isinstance(jugement, dict) else None
    if saisis is not None and not isinstance(saisis, list):
        raise ValueError("« points » doit être une liste")
    vus = set()
    for t in saisis or []:
        i = t.get("id") if isinstance(t, dict) else None
        if i not in source:
            raise ValueError(f"point {i} : absent des points de l'étape 2")
        if i in vus:
            raise ValueError(f"point en double : {i}")
        vus.add(i)
        if est_code(source[i]):
            raise ValueError(f"point {i} : point « code », noté par le programme d'après le relevé ; ne le saisissez pas")
        p = copy.deepcopy(source[i])
        p.update({k: t[k] for k in SAISIS if k in t})
        points.append(p)
    sortie = {"points": points}
    if isinstance(jugement, dict) and jugement.get("note_par"):
        sortie["note_par"] = jugement["note_par"]
    if releve is not None:
        sortie["releve"] = releve
    return sortie


def main(argv):
    args = argv[1:]
    try:
        racine = None
        if "--racine" in args:
            k = args.index("--racine")
            racine = args[k + 1] if k + 1 < len(args) else None
            args = args[:k] + args[k + 2:]
            if racine is None:
                raise ValueError("--racine demande un dossier")
        if len(args) not in (2, 3) or (len(args) == 3) != (racine is not None):
            print(__doc__, file=sys.stderr)
            return 2
        nt = _noter()
        sources = nt.charger_sources(args[0], args[1])
        releve = nt.releve_avec_racine(args[2], racine) if racine is not None else None
        brut = "" if sys.stdin.isatty() else sys.stdin.read()
        try:
            jugement = json.loads(brut) if brut.strip() else {}
        except ValueError:
            raise ValueError("l'entrée standard n'est pas du JSON")
        res = construire(sources, releve, jugement)
    except (ValueError, OSError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
