# Veille : ce que Claude pourrait faire de natif

**Règle de retrait.** Quand Anthropic livre la fonction native d'une pièce, nous retirons notre contournement et nous renvoyons au réglage natif de Claude. Ce qui reste à nous est dit dans la dernière colonne.

| Pièce | Ce que Claude pourrait offrir | Ce qui reste à nous |
|---|---|---|
| `audit` (inventaire et forme des skills) | un contrôle natif de la forme des skills | les cinq axes sur le processus métier, les validations humaines, la matrice |
| `verifier_fiche.py` | des réglages natifs par organisation avec un formulaire | le contenu de la fiche, qui vient de nos rendez-vous |
| `verifier_anonymat.py` et `schema-trace.json` | des statistiques natives d'usage lisibles par un prestataire | le contrôle de l'anonymat des traces que l'audit lit |
| `noter.py` | rien de probable : c'est notre méthode | la grille, les notes, la case de la matrice, le total et le tri des pratiques du guide |
| `releve_projet.py` | rien de probable : c'est notre méthode | les comptes sur une racine de projet (skills, règles, secrets comptés sans les ouvrir, MCP) |
| `construire_entree.py` | rien de probable : c'est notre méthode | l'assemblage de l'entrée de la matrice CCA : les points « code » repris en entier de l'étape 2, sans copie par le modèle |
| `grille-bonnes-pratiques.md` | un contrôle natif de la forme des skills | la grille Bubble Invest (25/11/2026), à revérifier avant usage |
| `matrice-cca` | une auto-évaluation de maturité agentique publiée par Anthropic (alors : on s'y aligne) | la note par domaine du guide (F1-F5, P1-P7), les preuves, jamais mêlée aux cinq axes de l'audit |
| `matrice-risques` | un registre natif de risques par processus | les cotes avant et après l'IA, les validations humaines, la case probabilité par impact |
| Bloc des garde-fous | des permissions natives « lecture seule » par extension | rien : on retire le texte et on renvoie au réglage |
| `Pratiques du guide` | une auto-évaluation de maturité publiée par Anthropic (alors : on retire les points génériques) | le lien aux besoins que le client a dits, la lecture par métier, le suivi ; revue chaque semaine dans la veille IA, chaque point porte sa date de dernière vérification (`verifie_le`) |
| `registre.json` | une nouvelle édition du guide (pages et phrases changent) | l'empreinte du fichier de points échoue : les points sont relus avant toute nouvelle version |
