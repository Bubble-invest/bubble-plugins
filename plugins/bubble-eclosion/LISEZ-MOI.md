# Bubble Éclosion : le Diagnostic

Cette extension ajoute à votre Claude un outil : le **Diagnostic**. Il vous pose des questions sur la façon dont votre équipe travaille, puis écrit un seul document dans votre dossier.

## Ce que fait le Diagnostic

Il avance en cinq parties, dans cet ordre, et vous demande votre accord entre chaque partie :

1. **Cartographie** : qui fait quoi, avec quels outils, où l'on perd du temps (un tableau et un schéma).
2. **Besoins** : ce qui vous aiderait vraiment.
3. **Notation Bubble** : cinq axes, de 0 à 3. Chaque note s'appuie sur une preuve que vous avez donnée. Sans preuve, l'axe est marqué « non évalué ».
4. **Risques avant et après l'IA** : pour chaque processus, ce qui pourrait mal tourner aujourd'hui, et ce que l'IA change.
5. **Priorités** : de trois à sept pistes, classées par intérêt et par effort.

## Ce que vous obtenez

Un document nommé « Diagnostic - votre cabinet - date », rangé dans le dossier que vous choisissez. Rien d'autre, à part une ligne de suivi décrite dans le fichier GARDE-FOUS.

## Ce qu'il ne fait jamais

Il n'envoie rien, ne partage rien, ne déplace rien, ne supprime rien. Il travaille en brouillon. Tout est expliqué dans GARDE-FOUS.md, écrit pour que votre propre Claude puisse le relire et le confirmer.

## Comment l'utiliser

Dites à Claude : « Fais le Diagnostic de notre cabinet ». Si vous avez une fiche client Bubble, donnez-la : les questions s'y adaptent. Sinon, il le dit en une phrase et pose quatre questions pour commencer.

## Comment l'installer

**Voie principale : la synchronisation GitHub.** Bubble vous indique le dépôt GitHub à synchroniser. Pour que cela fonctionne, Cowork et les compétences (Skills) doivent être activés pour votre organisation. Le propriétaire de votre organisation (l'« Owner » dans Claude) fait ceci une seule fois :

1. Dans Claude, ouvrir les réglages de l'organisation, puis « Plugins et compétences ».
2. Choisir « Ajouter », puis « Synchroniser depuis GitHub ».
3. Autoriser l'application Claude sur GitHub, choisir le dépôt que Bubble lui indique, et laisser la synchronisation automatique activée.
4. Une fois la synchronisation faite, choisir comment l'extension arrive dans l'équipe :
   - « disponible » : chacun la trouve dans Personnaliser, puis Plugins, puis Découvrir, et l'installe s'il le souhaite ;
   - « installée par défaut » : elle est déjà installée pour tout le monde, rien à faire de leur côté.

Les mises à jour arrivent d'elles-mêmes tant que la synchronisation automatique reste activée. Sinon, le bouton « Re-sync » les récupère à la main. Vos collègues n'ont pas besoin d'accès au dépôt. Aucune commande à taper, rien à installer sur les postes.

**Si votre organisation ne voit pas le dépôt :** Bubble vous fournit l'extension en fichier zip daté (son nom porte la date et une empreinte). C'est la voie de secours.

**Voie de secours : le fichier zip, dans Cowork.** Le propriétaire de votre organisation (l'« Owner ») téléverse le zip une fois dans Cowork, dans la liste des extensions de l'organisation, puis le met à disposition de l'équipe. Aucune commande à taper, rien à installer sur les postes.

Dans les deux cas, c'est le même contenu, avec la même empreinte.

## Comment le retirer

L'Owner retire « bubble-eclosion » de la liste des extensions de l'organisation (ou chacun la retire dans sa liste d'extensions). Si l'extension vient de la synchronisation GitHub, l'Owner peut aussi retirer le dépôt synchronisé : l'extension disparaît avec lui. Rien d'autre n'est installé sur votre poste. Vos documents restent chez vous.
