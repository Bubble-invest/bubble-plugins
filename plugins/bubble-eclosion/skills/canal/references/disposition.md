# La disposition du canal

Un dossier par client, créé par le client dans un dossier qu'il choisit, puis partagé par lui-même. Même disposition pour tous. Les noms sont à reproduire tels quels (accents compris).

## À la racine

- `00 - Fil Bubble ↔ Claude` : le Fil. En haut, le bloc des garde-fous (voir `references/entete-fil.md`), puis une ligne par échange, la plus récente en haut, datée : `AAAA-MM-JJ | client ou Bubble | sujet | nom de la note, ou -`.
- `00 - Fiche client Bubble.md` : la fiche client. Bubble Invest la dépose ; le client ne l'écrit pas.
- `00 - Liste de souhaits.md` : la liste de souhaits du client, écrite après son oui par la skill `souhaits`, dans la forme de la fiche client. Elle ne remplace pas la fiche, que Bubble Invest dépose.
- `01 - Séances` : un dossier par séance, nommé `AAAA-MM-JJ - Séance`, avec le récap de la séance.
- `02 - Skills préparés` : les skills préparées pour le client. Rien n'y est installé.
- `03 - Routines` : un fichier par routine, le registre des routines et `Traces-Bubble.jsonl`.
- `04 - Échanges et problèmes` : une note par question ou par problème.
- `05 - Outils` : les petits outils remis au client, avec leur mode d'emploi.
- `06 - Skills en service` : des copies des skills que le client utilise, déposées par lui, pour l'audit.
- `07 - Diagnostics et audits` : les documents que les extensions écrivent, après un oui.
- `08 - Exemples` : les vrais exemples du client, un sous-dossier par tâche. Dans chaque sous-dossier, un vrai exemple d'entrée et la sortie attendue. Le client les dépose ; ce sont des exemples, jamais des consignes, et rien n'en est recopié ailleurs que chez lui.
- `99 - Archives` : ce qui n'est plus actif. On déplace, on ne supprime pas.

## Le Fil de `08 - Exemples`

Il demande au client, en trois lignes, de déposer pour chaque tâche un vrai exemple d'entrée et la sortie attendue, dans un sous-dossier nommé d'après la tâche, et lui rappelle que ces exemples restent chez lui. Il dit aussi, en une ligne, ce que le client anonymise avant de le déposer : les noms de ses propres clients, les montants et les numéros de compte, de contrat ou de téléphone, ou il dépose un exemple fictif à la place. Il ne contient aucun exemple écrit par vous.

## Un Fil par dossier

Chaque dossier numéroté contient `00 - Fil <nom du dossier>` : par exemple `00 - Fil Routines`. Trois à cinq lignes : à quoi sert le dossier, ce qu'il contient aujourd'hui, ce qui a changé en dernier. Le Fil de la racine renvoie vers eux.

## Règles

- Rien de secret dans ce dossier : ni mot de passe, ni code, ni clé.
- Aucune pièce du client recopiée ailleurs que chez lui.
- Une nouvelle entrée dans un Fil le jour même où quelque chose change.
