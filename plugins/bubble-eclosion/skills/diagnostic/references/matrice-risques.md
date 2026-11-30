# La matrice des risques, avant et après l'IA

Pour chaque processus cartographié, deux cotes : **avant l'IA** (la situation actuelle) et **après l'IA** (si l'on met en place la piste retenue).

- **Probabilité** : 1 rare, 2 possible, 3 fréquent.
- **Impact** : 1 gênant, 2 coûteux ou pénible à réparer, 3 grave ou impossible à rattraper.
- **Case** : probabilité multipliée par impact. 1 à 2 : faible. 3 à 4 : moyen. 6 à 9 : élevé.

Le tableau du Diagnostic a une ligne par processus : `Processus | Avant l'IA | Après l'IA | Variation`. Chaque cote s'écrit « 3 × 2 = 6, élevé ». La variation vaut « baisse », « stable » ou « hausse ». L'IA peut aussi faire monter un risque : le dire.

Les cotes viennent de la conversation, avec une phrase de justification. Sans justification : « non évalué ». Les cases se calculent avec `noter.py cellule P I` ou, pour tous les processus à la fois, `noter.py matrice -` (entrée standard, sans créer de fichier ; liste « processus », chacun avec « nom », « avant » et « apres », eux-mêmes avec « probabilite » et « impact »).
