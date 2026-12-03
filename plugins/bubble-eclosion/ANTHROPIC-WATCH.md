# Si Anthropic le livre, on abandonne cette pièce

Pour chaque pièce de l'extension : ce qui la rendrait inutile, et ce qui resterait à nous.

**Règle de retrait.** Quand Anthropic livre la fonction native d'une pièce, nous retirons notre contournement et nous renvoyons au réglage natif de Claude. Ce qui reste à nous est dit dans la dernière colonne.

| Pièce | On la supprime ou on la réduit si Anthropic livre… | Ce qui reste à nous |
|---|---|---|
| `diagnostic` (parties 1 et 2 : cartographie, besoins) | une interview native de découverte des processus dans Claude, ou la création de skills à partir du travail observé | nos questions et le passage à la notation |
| `diagnostic` (parties 3 à 5 : notation, risques, priorités) | un rapport natif de risques IA pour un espace de travail, ou des conseils natifs sur « quoi automatiser ensuite » | la grille, la règle de la preuve, la comparaison avant/après par processus, le lien avec nos séances |
| `souhaits` | une interview native de découverte des usages dans Claude, ou un formulaire natif de recueil des besoins d'un espace de travail | nos questions, l'ordre usages puis souhaits puis détail, la forme de la liste (celle de la fiche client) |
| `canal` | une création native de dossiers partagés, ou des connecteurs de dossier d'équipe | la disposition fixe, le Fil, la règle « on ne partage rien nous-mêmes » |
| `parcours` | un parcours d'adoption guidé natif dans Cowork | l'ordre des six étapes, les contrôles « Terminé quand », les zones et la grille de délégation |
| `verifier_canal.py` | un contrôle natif d'un dossier partagé | la disposition du canal et la lecture du Fil |
| `noter.py` | rien de probable : c'est notre méthode | la grille, les notes, la case de la matrice |
| `releve_projet.py` | rien de probable : c'est notre méthode | les comptes sur une racine de projet |
| `verifier_fiche.py` | des réglages natifs par organisation avec un formulaire | le contenu de la fiche, qui vient de nos rendez-vous |
| `fiche-client.modele.md` | des réglages natifs par organisation avec un formulaire | le contenu de la fiche |
| `releve-hebdo` | une tâche planifiée native qui sait rendre compte de ses passages à un prestataire, ou des statistiques natives d'usage lisibles par lui | le choix des chiffres relevés, la règle « rien n'est deviné », la lecture pour la maintenance |
| `verifier_trace.py` | des statistiques natives d'usage lisibles par un prestataire | la lecture des traces pour la maintenance |
| `schema-trace.json` | des statistiques natives d'usage lisibles par un prestataire | la lecture des traces pour la maintenance |
| `revue-independante` | une relecture native par une seconde instance sans historique | les listes de contrôle par objet et par phase, la règle « les fichiers, pas les conclusions » |
| `recette` | un suivi natif de jalons de projet | les jalons posés par Bubble, les contrôles « Terminé quand », le mémo de clôture |
| `verifier_recette.py` | un contrôle natif d'un dossier partagé | la lecture des jalons, de l'état « en essai » et des pièces liées à l'extension |
| `suivi-routines` | un suivi natif des tâches planifiées avec leur verdict | la règle « le dernier verdict, pas terminé », la lecture du registre |
| `suivi.py` | un tableau de bord natif des tâches planifiées | la lecture du registre et des comptes rendus du client |
| `salle-des-machines` | une page de suivi native d'un espace partagé | la page unique du dossier, ses cinq sections, la règle « rien qui ne soit dans un fichier » |
| `rendre_salle.py` | un rendu natif d'un tableau en page visuelle | le rendu de notre page, avec ses lacunes |
| Bloc des garde-fous de chaque skill | des permissions natives « brouillons seulement » par extension | rien : on retire le texte et on renvoie au réglage |
| Zip daté et marketplace privée | une boutique privée avec des licences à durée limitée | rien : on y passe |
