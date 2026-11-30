# La grille Bubble

Cinq axes, notés de 0 à 3. Chaque note doit s'appuyer sur **une preuve écrite** : une phrase de la personne, une pièce montrée, un constat dans un document. Sans preuve, l'axe est « non évalué ». On ne devine jamais.

| Axe (identifiant) | La question |
|---|---|
| Fiabilité des chiffres et des contrôles (`fiabilite_chiffres`) | Les totaux et les montants sont-ils vérifiés avant d'être utilisés ? |
| Validations humaines (`garde_fous_humains`) | Une personne valide-t-elle ce qui part vers l'extérieur ou ce qui ne se rattrape pas ? |
| Données (`donnees`) | Sait-on où sont les données, qui y accède, et sont-elles rangées de façon stable ? |
| Robustesse et essais (`robustesse_tests`) | Les outils et modèles sont-ils essayés sur un cas test avant usage réel ? |
| Maintenance (`maintenance`) | Quelqu'un est-il chargé de tenir les outils à jour, et sait-on ce qui a changé ? |

## L'échelle

| Note | Sens |
|---|---|
| 0 | Rien en place. |
| 1 | Une habitude, rien d'écrit ni de régulier. |
| 2 | En place et écrit, mais incomplet ou pas toujours suivi. |
| 3 | En place, écrit, suivi, et vérifié par une autre personne. |

## La note d'ensemble

On additionne les axes évalués et on les rapporte à leur maximum (3 par axe évalué). A à partir de 80 %, B de 60 % à 79 %, C de 40 % à 59 %, D en dessous. La note dit toujours sur combien d'axes elle repose (« 4 critères sur 5 »). Aucun axe évalué : « non noté ».

Le calcul se fait avec `noter.py notes -` : le calcul est passé par l'entrée standard (le `-` la désigne), sans créer aucun fichier dans le dossier du client. Si le programme ne peut pas tourner, faire le calcul à la main avec ce tableau et écrire « calcul non vérifié par programme » dans le Diagnostic.

## Format du fichier d'entrée

Un fichier JSON avec la liste « criteres », chaque critère ayant « axe » (l'identifiant ci-dessus), « score » (0 à 3, ou rien) et « preuve » (une phrase).
