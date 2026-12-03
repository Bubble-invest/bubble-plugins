# Modèle de rapport : matrice CCA

Usage interne uniquement pour l'instant (version cliente : carte 4193). Ce rapport est distinct du document « Audit - <nom> - date » de la skill `audit` : il n'en reprend ni la note A à D, ni le total sur cinq axes, et l'audit client ne reprend jamais ce tableau.

```
# Matrice CCA — <projet> — <date>
## 1. Ce qui a été lu
## 2. Score par domaine
## 3. Points « non évalué »
## 4. Bilan cca100
## 5. Écarts et corrections proposées
## Ce que cette matrice ne couvre pas
## Comment les scores ont été calculés
```

**1. Ce qui a été lu** : la racine du projet, le guide (ccaf, ccap ou les deux), les mesures du relevé et leurs comptes. Chaque élément illisible ou absent est listé avec sa raison. Aucun contenu de secret, aucun nom de personne, aucun extrait de prompt.

**2. Score par domaine** : un tableau, un seul total par domaine, rendu par `noter.py matrice-cca` (recopié, jamais calculé de tête) :

| Domaine | Total | Maximum | Points notés | Non évalués |
|---|---|---|---|---|
| F1 | … | … | … | … |

Une ligne par domaine présent (F1 à F5, P1 à P7). Aucune ligne « Total général », aucune somme entre domaines, aucune note sur cinq axes, aucune lettre.

**3. Points « non évalué »** : chaque point sans score, avec sa raison (aucune preuve écrite, preuve refusée, fichier illisible, pas de traces de session, source refusée). Jamais compté 0.

**4. Bilan cca100** : les trois nombres de `verifier_points.py --cible cca100 --bilan` (compétences notées / lignes, repères reliés / repères, points code / mesurables), ou « bilan cca100 non lancé ».

**5. Écarts et corrections proposées** : pour chaque point sous 2, l'emplacement de la preuve et une correction écrite en texte, classée 1 à faire, 2 utile, 3 mineur. Jamais appliquée.

**Ce que cette matrice ne couvre pas** (phrase fixe) : « Cette matrice mesure la maturité de travail avec l'IA selon la grille du guide. Elle ne teste pas la sécurité en profondeur : ce travail appartient à des spécialistes. Elle n'est ni une norme ni une certification. »

**Comment les scores ont été calculés** : les commandes lancées, le bloc de calcul en `json` (sans valeur de secret ni nom de personne), et la mention « calcul non vérifié par programme » si le programme n'a pas pu tourner.
