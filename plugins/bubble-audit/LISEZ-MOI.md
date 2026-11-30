# Bubble Audit

Cette extension relit les skills, les routines et les processus qui utilisent l'IA dans votre équipe, et vous remet un seul document avec des notes, des preuves, des corrections proposées en texte.

- Elle lit seulement ce que vous lui montrez. Elle ne modifie, n'envoie, ne déplace et ne supprime rien.
- Elle écrit un seul document, `Audit - <nom> - AAAA-MM-JJ.md`, dans le dossier que vous choisissez, après votre oui.
- Elle ne teste pas la sécurité en profondeur : ce travail appartient à des spécialistes (voir le paragraphe fixe de chaque audit).

## Nouveau dans la version 0.2.0 : « Pratiques du guide »

L'audit compare aussi votre façon de travailler avec l'IA aux pratiques décrites dans un guide publié pour votre secteur (pour la finance, le guide d'Anthropic sur les sociétés d'investissement). Votre secteur est lu sur votre fiche client ; s'il n'y figure pas, Claude vous le demande une fois.

- Chaque pratique reçoit un état : une note de 0 à 3 avec l'endroit où se trouve la preuve (« skill n° 3, étape 2 »), ou « non évalué » quand rien ne permet de juger, ou « déclaré, non vérifié » quand seule votre réponse en parle alors que la pratique demande un fichier. Une réponse seule ne dépasse jamais 1 sur 3.
- Une pratique qui ne concerne pas votre cabinet (par exemple une salle de marché) est marquée « non applicable » et n'est jamais comptée contre vous.
- Le document donne l'étape de maturité décrite par le guide, et les pratiques sur lesquelles elle repose.
- Les preuves citent un emplacement, jamais un nom, un montant ni un dossier de client.
- Chaque ligne dit ce que Claude a fait (lire, juger) et ce qu'un petit programme a fait (compter, additionner, contrôler).
- Ce sont les pratiques que décrit le guide : ni une norme, ni une garantie.

Elle s'appuie aussi sur la grille de bonnes pratiques de Bubble sur la forme des skills (41 points).

## Comment l'installer

**Voie principale : la synchronisation depuis GitHub.** Pour la durée de notre accompagnement, Bubble vous ouvre l'accès à son dépôt privé, puis le referme à la fin. Le propriétaire de votre organisation (l'« Owner » dans Claude) va dans les réglages de l'organisation, rubrique « Plugins & skills », choisit « Add » puis « Sync from GitHub », autorise l'application GitHub de Claude et sélectionne notre dépôt privé. Les membres de l'équipe n'ont besoin d'aucun accès au dépôt : ils trouvent l'extension dans « Customize », rubrique « Plugins », onglet « Discover ». Quand Bubble publie une nouvelle version, l'Owner clique sur « Re-sync ». Aucune commande à taper, rien à installer sur les postes.

**Si votre organisation ne voit pas le dépôt, Bubble vous fournit l'extension en fichier zip daté** (son nom porte la date et une empreinte). L'Owner le téléverse une fois dans la liste des extensions de l'organisation, puis le met à disposition de l'équipe.

Dans les deux cas, c'est le même contenu : l'empreinte inscrite dans le fichier RELEASE-SHA256.txt est identique.

## Comment le retirer

L'Owner retire « bubble-audit » de la liste des extensions de l'organisation, ou retire le dépôt synchronisé (chacun peut aussi la retirer de sa propre liste d'extensions). Rien d'autre n'est installé sur votre poste. Vos documents restent chez vous.

Version 0.2.0.
