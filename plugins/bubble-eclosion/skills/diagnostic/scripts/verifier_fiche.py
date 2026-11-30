#!/usr/bin/env python3
"""Vérifie une fiche client Bubble contre le modèle (bibliothèque standard seulement).

Usage : verifier_fiche.py fiche.md|- [--sources] [--cabinet NOM]
  --sources  mode interne Bubble : chaque ligne renseignée doit finir par [source : ...]
  -          lit la fiche sur l'entrée standard
  --cabinet  refuse la fiche si elle porte le nom d'un autre cabinet
Sortie : « Fiche utilisable. » (code 0) ou la liste des problèmes (code 1). Fichier illisible : code 2.
"""
import re
import sys

SECTIONS = ["Secteur", "Taille de l'équipe", "Outils utilisés", "Difficultés", "Priorités",
            "Niveau de prudence souhaité", "Ce qui ne doit jamais être automatisé"]
QUESTIONS = "Questions pour l'appel avant la visite"
TRANCHES = ["1 à 5", "6 à 10", "11 à 25", "26 à 50", "plus de 50"]
NIVEAUX = ["Standard", "Renforcé", "Maximal"]
VIDE = "à confirmer"

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TEL = re.compile(r"(?<!\d)(?:\+?\d{2}[ .]?|0)\d(?:[ .]?\d{2}){4}(?!\d)")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}\b")
TITRE = re.compile(r"\b(?:M\.|Mme|Mlle|Madame|Monsieur|Maître|Me|Dr|Docteur)\s+[A-ZÉÈÀ][\w'-]+")
PRENOMS = ("Jean Pierre Paul Jacques Michel Philippe Alain Patrick Nicolas Julien Thomas Marc Éric Eric Christophe Laurent "
           "David Olivier Stéphane Sébastien Antoine Vincent Maxime Alexandre Marie Sophie Isabelle Nathalie Catherine "
           "Sylvie Valérie Christine Céline Julie Camille Léa Emma Laura Claire Anne Élise Elise Hélène Hélène Sandrine "
           "Karine Aurélie Charlotte Pauline Émilie Emilie Florence Brigitte Martine").split()
PRENOM = re.compile(r"\b(?:" + "|".join(PRENOMS) + r")\s+[A-ZÉÈÀ][a-zéèêàïîôç'-]+")
MONTANT = re.compile(r"\d[\d  .,]*\s?(?:€|euros?\b|EUR\b)")
SOURCE = re.compile(r"\[source : [^\]]+\]\s*$")


def _donnees_personnelles(ligne):
    for nom, motif in (("adresse e-mail", EMAIL), ("numéro de téléphone", TEL), ("numéro de compte", IBAN),
                       ("nom de personne", TITRE), ("nom de personne", PRENOM), ("montant", MONTANT)):
        if motif.search(ligne):
            return nom
    return None


def verifier(texte, sources=False, cabinet=None):
    pb = []
    lignes = texte.splitlines()
    if not lignes or lignes[0].strip() != "# Fiche client Bubble":
        pb.append("titre « # Fiche client Bubble » manquant")
    entete = {}
    for l in lignes[:8]:
        m = re.match(r"(Cabinet|Date|Version du modèle) : (.+)$", l.strip())
        if m:
            entete[m.group(1)] = m.group(2).strip()
    for k in ("Cabinet", "Date", "Version du modèle"):
        if k not in entete:
            pb.append(f"ligne d'en-tête « {k} : » manquante")
    if "Date" in entete and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", entete["Date"]):
        pb.append("la date doit s'écrire AAAA-MM-JJ")
    if cabinet and entete.get("Cabinet") and entete["Cabinet"].strip().lower() != cabinet.strip().lower():
        pb.append(f"cette fiche appartient à un autre cabinet ({entete['Cabinet']})")
    titres = [l[3:].strip() for l in lignes if l.startswith("## ")]
    attendus = SECTIONS + ([QUESTIONS] if QUESTIONS in titres else [])
    for t in titres:
        if t not in attendus:
            pb.append(f"section non prévue : {t}")
    if [t for t in titres if t in attendus] != attendus or len(titres) != len(set(titres)):
        pb.append("sections manquantes, en double ou dans le désordre")
    cur, contenu = None, {}
    for l in lignes:
        if l.startswith("## "):
            cur = l[3:].strip(); contenu[cur] = []
        elif cur is not None and l.startswith("- "):
            contenu[cur].append(l[2:].strip())
        elif cur is None and l.strip().startswith(("<", "Modèle vide")):
            pass
    for l in lignes:
        if "<" in l and ">" in l and re.search(r"<[^>]+>", l):
            pb.append("texte du modèle non rempli : " + l.strip()[:60])
            break
    for t in SECTIONS:
        if t in contenu and not contenu[t]:
            pb.append(f"section vide : « {t} » (écrire « À confirmer »)")
    for t, items in contenu.items():
        for it in items:
            corps = SOURCE.sub("", it).strip()
            tel_quel = corps.lower().rstrip(".") == VIDE
            d = _donnees_personnelles(it)
            if d:
                pb.append(f"{d} refusé dans « {t} »")
            if sources and t != QUESTIONS and not tel_quel and not SOURCE.search(it):
                pb.append(f"ligne sans source dans « {t} » : {it[:50]}")
    for it in contenu.get("Taille de l'équipe", []):
        if SOURCE.sub("", it).strip().lower().rstrip(".") == VIDE:
            continue
        m = re.match(r"Tranche : (.+?)(?: \[source : [^\]]+\])?$", it)
        if not m or (m.group(1) not in TRANCHES and m.group(1).lower() != VIDE):
            pb.append("« Tranche : » doit valoir " + ", ".join(TRANCHES) + " ou « À confirmer »")
    for it in contenu.get("Niveau de prudence souhaité", []):
        if SOURCE.sub("", it).strip().lower().rstrip(".") == VIDE:
            continue
        m = re.match(r"Niveau : (.+?)(?: \[source : [^\]]+\])?$", it)
        if not m or (m.group(1) not in NIVEAUX and m.group(1).lower() != VIDE):
            pb.append("« Niveau : » doit valoir " + ", ".join(NIVEAUX) + " ou « À confirmer »")
    return pb


def main(argv):
    a, sources, cabinet, chemin = argv[1:], False, None, None
    while a:
        if a[0] == "--sources":
            sources, a = True, a[1:]
        elif a[0] == "--cabinet" and len(a) > 1:
            cabinet, a = a[1], a[2:]
        else:
            chemin, a = a[0], a[1:]
    if not chemin:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        texte = sys.stdin.read() if chemin == "-" else open(chemin, encoding="utf-8").read()
    except OSError as e:
        print(f"Erreur : fichier illisible ({e})", file=sys.stderr)
        return 2
    pb = verifier(texte, sources=sources, cabinet=cabinet)
    print("Fiche utilisable." if not pb else "\n".join(pb))
    return 1 if pb else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
