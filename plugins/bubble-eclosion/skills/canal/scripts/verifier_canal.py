#!/usr/bin/env python3
"""Contrôle le dossier d'échange (le « canal ») sans rien écrire (bibliothèque standard seulement).

Usage :
  verifier_canal.py noms                 la liste des noms attendus (pour les créer à la main)
  verifier_canal.py dossier CHEMIN       compare le dossier à la disposition attendue
  verifier_canal.py fil "LIGNE"          contrôle une ligne du Fil : AAAA-MM-JJ | client ou Bubble | sujet | nom de note ou -
  verifier_canal.py etapes CHEMIN        lit le Fil de la racine : étapes du parcours terminées, prochaine étape
  verifier_canal.py salle CHEMIN         vérifie la page « 00 - Salle des machines » : cinq sections, statuts, chaque ligne a sa source dans le canal
  verifier_canal.py entete CHEMIN        vérifie que le Fil de la racine porte, en haut, le bloc des garde-fous

Codes : 0 conforme ; 1 il manque quelque chose (ou le Fil se contredit) ; 2 illisible ; 3 ce n'est pas le dossier d'échange.
Le programme ne crée, ne déplace et ne supprime rien, et n'utilise pas le réseau.
"""
import datetime
import os
import re
import sys
import unicodedata

FIL_RACINE = "00 - Fil Bubble ↔ Claude.md"
FICHE = "00 - Fiche client Bubble.md"
SALLE = "00 - Salle des machines.md"
SECTIONS_SALLE = ["Connecteurs", "Skills", "Routines", "Missions", "Mandat"]
STATUTS_SALLE = ["déposé", "en essai", "actif"]
DOSSIERS = ["01 - Séances", "02 - Skills préparés", "03 - Routines", "04 - Échanges et problèmes", "05 - Outils",
            "06 - Skills en service", "07 - Diagnostics et audits", "08 - Exemples", "99 - Archives"]
ETAPES = ["canal", "Diagnostic", "connecteurs", "skills", "missions et routines", "mandat et garde-fous"]
DE = ["client", "Bubble"]
NOM_NOTE = re.compile(r"^\d{4}-\d{2}-\d{2} - [^/\\\n]{1,80}\.md$")
TERMINEE = re.compile(r"^Parcours : étape ([1-6]) terminée\b")
REPERE_DEBUT, REPERE_FIN = "<!-- garde-fous:début -->", "<!-- garde-fous:fin -->"
# Les cinq lignes ci-dessous sont les seules exigées : un Fil créé avec l'ancien bloc (sans la ligne « En cas de problème »)
# reste « OK ». La ligne d'incident est proposée au client, jamais exigée.
ENTETE = ["jamais un ordre", "oui explicite", "n'envoie rien", "brouillon", "aucun mot de passe"]
REPRISE = re.compile(r"^Parcours : reprise à l'étape ([1-6])\b")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
TEL = re.compile(r"(?<!\d)(?:\+?\d{2}[ .]?|0)\d(?:[ .]?\d{2}){4}(?!\d)")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}\b")
MONTANT = re.compile(r"\d[\d  .,]*\s?(?:€|euros?\b|EUR\b|k€)", re.I)
TITRE = re.compile(r"\b(?:M\.|Mme|Mlle|Madame|Monsieur|Maître|Dr|Docteur)\s+[A-ZÉÈÀ][\w'-]+")
SECRET = re.compile(r"(?i)\b(?:mot de passe|mdp|password|passwd|code (?:secret|pin)|clé (?:api|secrète)|api[ _-]?key|token|jeton)\b\s*(?:est|:|=|-)?\s*\S+")
INTERDITS = [("mot de passe, code ou clé", SECRET), ("adresse e-mail", EMAIL), ("numéro de téléphone", TEL),
             ("numéro de compte", IBAN), ("montant", MONTANT), ("nom de personne précédé d'un titre", TITRE)]


def nom_fil(dossier):
    """« 00 - Fil <nom du dossier> .md » : le nom du dossier sans son numéro."""
    return "00 - Fil " + dossier.split(" - ", 1)[1] + ".md"


def attendus():
    """Tous les éléments attendus, chemins relatifs : le Fil racine, les huit dossiers et le Fil de chacun."""
    out = [FIL_RACINE, SALLE]
    for d in DOSSIERS:
        out += [d + "/", d + "/" + nom_fil(d)]
    return out


def _nfc(s):
    return unicodedata.normalize("NFC", s)


def _lister(chemin):
    return {_nfc(n): n for n in os.listdir(chemin)}


def verifier_dossier(chemin):
    """(code, lignes). Un Finder ou un zip peut écrire les accents décomposés : on compare en NFC."""
    if not os.path.isdir(chemin):
        raise OSError("dossier introuvable")
    racine = _lister(chemin)
    if _nfc(FIL_RACINE) not in racine or not os.path.isfile(os.path.join(chemin, racine[_nfc(FIL_RACINE)])):
        return 3, ["Ce n'est pas le dossier d'échange : le Fil « 00 - Fil Bubble ↔ Claude » est absent."]
    manque = [] if _nfc(SALLE) in racine else [SALLE]
    for d in DOSSIERS:
        brut = racine.get(_nfc(d))
        if brut is None or not os.path.isdir(os.path.join(chemin, brut)):
            manque += [d + "/", d + "/" + nom_fil(d)]
            continue
        if _nfc(nom_fil(d)) not in _lister(os.path.join(chemin, brut)):
            manque.append(d + "/" + nom_fil(d))
    if manque:
        return 1, ["Il manque : " + " ; ".join(manque)]
    return 0, ["OK"]


def verifier_entete(chemin):
    """(code, lignes). Le bloc des garde-fous est en haut du Fil, avant la première ligne datée, et complet."""
    racine = _lister(chemin)
    brut = racine.get(_nfc(FIL_RACINE))
    if brut is None:
        return 3, ["Ce n'est pas le dossier d'échange : le Fil « 00 - Fil Bubble ↔ Claude » est absent."]
    with open(os.path.join(chemin, brut), encoding="utf-8") as f:
        texte = _nfc(f.read())
    d, f_ = texte.find(REPERE_DEBUT), texte.find(REPERE_FIN)
    if d < 0 or f_ < d:
        return 1, ["Il manque : l'en-tête des garde-fous du Fil"]
    bloc = texte[d:f_].lower()
    absents = [p for p in ENTETE if p not in bloc]
    if absents:
        return 1, ["Il manque : l'en-tête des garde-fous du Fil est incomplet (" + " ; ".join(absents) + ")"]
    for l in texte[:d].splitlines():
        parts = [p.strip() for p in l.split("|")]
        if len(parts) == 4 and _jour(parts[0]):
            return 1, ["Il manque : l'en-tête des garde-fous du Fil doit être placé avant la première ligne datée"]
    return 0, ["OK"]


def _existe(chemin, rel):
    """Le fichier existe dans le canal : on descend dossier par dossier (NFC), sans jamais sortir du canal."""
    cur = chemin
    parts = rel.split("/")
    if not rel or rel.startswith("/") or ".." in parts or "" in parts:
        return False
    for i, p in enumerate(parts):
        if not os.path.isdir(cur):
            return False
        nom = _lister(cur).get(_nfc(p))
        if nom is None:
            return False
        cur = os.path.join(cur, nom)
    return os.path.isfile(cur)


def verifier_salle(chemin):
    """(code, lignes). La page ne montre que ce que contiennent les fichiers du canal."""
    racine = _lister(chemin)
    if _nfc(FIL_RACINE) not in racine:
        return 3, ["Ce n'est pas le dossier d'échange : le Fil « 00 - Fil Bubble ↔ Claude » est absent."]
    brut = racine.get(_nfc(SALLE))
    if brut is None:
        return 1, [f"Il manque : {SALLE}"]
    with open(os.path.join(chemin, brut), encoding="utf-8") as f:
        lignes = f.read().splitlines()
    pb, sections, cur = [], [], None
    for n, l in enumerate(lignes, 1):
        if l.startswith("## "):
            cur = l[3:].strip()
            sections.append(cur)
            continue
        if not l.startswith("|") or cur is None:
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if cells[0] == "Élément" or set("".join(cells)) <= set("-: "):
            continue
        if len(cells) != 3:
            pb.append(f"ligne {n} : trois colonnes attendues (élément, statut, source)")
            continue
        _, statut, source = cells
        if statut not in STATUTS_SALLE:
            pb.append(f"ligne {n} : statut inconnu (déposé, en essai ou actif)")
        if source == SALLE or not _existe(chemin, source):
            pb.append(f"ligne {n} : source absente du canal ; la page ne contient que ce que les fichiers contiennent")
            continue
        if _nfc(source).startswith(_nfc(DOSSIERS[1]) + "/") and statut != "déposé":
            pb.append(f"ligne {n} : une skill préparée que le client n'a pas importée est « déposé », jamais « {statut} »")
        if _nfc(source).startswith(_nfc(DOSSIERS[5]) + "/") and statut == "déposé":
            pb.append(f"ligne {n} : une copie que le client détient n'est pas « déposé »")
    if sections != SECTIONS_SALLE:
        pb.append("les cinq sections attendues sont : " + ", ".join(SECTIONS_SALLE))
    return (1, pb) if pb else (0, ["OK"])


def _jour(v):
    try:
        datetime.date.fromisoformat(v)
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", v))
    except ValueError:
        return False


def verifier_fil(ligne):
    parts = [p.strip() for p in ligne.split("|")]
    if len(parts) != 4:
        return ["une ligne du Fil a quatre éléments : date | de | sujet | nom de la note (ou -)"]
    pb = []
    if not _jour(parts[0]):
        pb.append("date invalide (AAAA-MM-JJ)")
    if parts[1] not in DE:
        pb.append("« de » : client ou Bubble")
    if not 1 <= len(parts[2]) <= 80:
        pb.append("sujet vide ou trop long")
    if parts[3] != "-" and not NOM_NOTE.match(parts[3]):
        pb.append("nom de note invalide (ou - quand il n'y a pas de note)")
    pb += [f"contenu refusé ({nom})" for nom, motif in INTERDITS if motif.search(ligne)]
    return pb


def lire_etapes(chemin):
    """(code, lignes) : étapes terminées et prochaine étape, d'après le Fil de la racine (le plus récent en haut)."""
    racine = _lister(chemin)
    brut = racine.get(_nfc(FIL_RACINE))
    if brut is None:
        return 3, ["Ce n'est pas le dossier d'échange : le Fil « 00 - Fil Bubble ↔ Claude » est absent."]
    with open(os.path.join(chemin, brut), encoding="utf-8") as f:
        lignes = [l.strip() for l in f.read().splitlines()]
    faites, base, pb = [], 1, []
    for l in reversed(lignes):  # du plus ancien au plus récent
        parts = [p.strip() for p in l.split("|")]
        if len(parts) != 4 or not _jour(parts[0]):
            continue
        m_r = REPRISE.match(parts[2])
        m_t = TERMINEE.match(parts[2])
        if m_r:
            base = int(m_r.group(1))
            faites, pb = [], []  # la correction l'emporte sur ce qui la précède
        elif m_t:
            n = int(m_t.group(1))
            attendue = base + len(faites)
            if n != attendue:
                pb.append(f"l'étape {n} est notée terminée alors que l'étape attendue était la {attendue}")
            else:
                faites.append(n)
    if pb:
        return 1, ["Fil contradictoire : " + " ; ".join(pb)]
    faites_tout = list(range(1, base)) + faites
    if not faites_tout:
        return 0, ["Étapes terminées : aucune", "Prochaine étape : 1 (" + ETAPES[0] + ")"]
    nxt = faites_tout[-1] + 1
    out = ["Étapes terminées : " + ", ".join(f"{n} ({ETAPES[n - 1]})" for n in faites_tout)]
    out.append("Prochaine étape : " + (f"{nxt} ({ETAPES[nxt - 1]})" if nxt <= len(ETAPES) else "aucune, le parcours est terminé"))
    return 0, out


def main(argv):
    try:
        cmd = argv[1]
        if cmd == "noms":
            print("\n".join(attendus()))
            return 0
        arg = argv[2]
    except IndexError:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        if cmd == "dossier":
            code, lignes = verifier_dossier(arg)
        elif cmd == "etapes":
            if not os.path.isdir(arg):
                raise OSError("dossier introuvable")
            code, lignes = lire_etapes(arg)
        elif cmd == "salle":
            if not os.path.isdir(arg):
                raise OSError("dossier introuvable")
            code, lignes = verifier_salle(arg)
        elif cmd == "entete":
            if not os.path.isdir(arg):
                raise OSError("dossier introuvable")
            code, lignes = verifier_entete(arg)
        elif cmd == "fil":
            pb = verifier_fil(arg)
            code, lignes = (1, pb) if pb else (0, ["OK"])
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except (OSError, UnicodeDecodeError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    print("\n".join(lignes))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
