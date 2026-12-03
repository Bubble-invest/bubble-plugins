# Bubble Audit

Cette extension relit les skills, les routines et les processus qui utilisent l'IA dans votre équipe, et vous remet un seul document avec des notes, des preuves, des corrections proposées en texte.

- Elle commence par le dossier d'échange avec Bubble (le canal) : vos skills en service, vos routines et leur registre, les traces (dont elle contrôle qu'elles ne contiennent ni nom ni texte libre) et les notes ouvertes. Ce qu'elle n'a pas pu lire est listé « non audité », avec la raison. Elle cherche aussi la fiche client à la racine du canal, déposée par Bubble Invest : sans elle, elle travaille en mode générique.
- Elle lit seulement ce que vous lui montrez. Elle ne modifie, n'envoie, ne déplace et ne supprime rien.
- Elle écrit un seul document, `Audit - <nom> - AAAA-MM-JJ.md`, dans le dossier que vous choisissez (le dossier `07 - Diagnostics et audits` du canal, par exemple), après votre oui.
- Elle ne teste pas la sécurité en profondeur : ce travail appartient à des spécialistes (voir le paragraphe fixe de chaque audit).

## Nouveau dans la version 0.2.0 : « Pratiques du guide »

L'audit compare aussi votre façon de travailler avec l'IA aux pratiques décrites dans un guide publié pour votre secteur (pour la finance, le guide d'Anthropic sur les sociétés d'investissement). Votre secteur est lu sur votre fiche client ; s'il n'y figure pas, Claude vous le demande une fois.

- Chaque pratique reçoit un état : une note de 0 à 3 avec l'endroit où se trouve la preuve (« skill n° 3, étape 2 »), ou « non évalué » quand rien ne permet de juger, ou « déclaré, non vérifié » quand seule votre réponse en parle alors que la pratique demande un fichier. Une réponse seule ne dépasse jamais 1 sur 3.
- Une pratique qui ne concerne pas votre cabinet (par exemple une salle de marché) est marquée « non applicable » et n'est jamais comptée contre vous.
- Le document donne l'étape de maturité décrite par le guide, et les pratiques sur lesquelles elle repose.
- Les preuves citent un emplacement, jamais un nom, un montant ni un dossier de client.
- Chaque ligne dit ce que Claude a fait (lire, juger) et ce qu'un petit programme a fait (compter, additionner, contrôler).
- Ce sont les pratiques que décrit le guide : ni une norme, ni une garantie.

## Comment l'installer

**Voie principale : le lien GitHub, dans l'application.** Dans l'application Claude (Cowork), ouvrez le répertoire des extensions, choisissez « Ajouter une marketplace », collez `https://github.com/Bubble-invest/bubble-plugins`, puis activez l'extension. Aucune commande à taper. Sous Windows, Git doit être installé sur le poste : c'est un prérequis de ce lien ; sans Git, passez par le fichier zip.

**Autre voie : le fichier zip.** Bubble vous remet un fichier zip daté (son nom porte la date et une empreinte). Le propriétaire de votre organisation (l'« Owner » dans Claude) le téléverse une fois dans Cowork, dans la liste des extensions de l'organisation, puis le met à disposition de l'équipe. Aucune commande à taper, rien à installer sur les postes.

Dans les deux cas, c'est le même contenu : l'empreinte inscrite dans le fichier RELEASE-SHA256.txt est identique.

## Comment le retirer

Dans l'application, retirez « bubble-audit » de la liste de vos extensions (ou, avec le zip, l'Owner la retire de la liste de l'organisation), et retirez la marketplace pour ne plus recevoir de mises à jour. Vos audits restent chez vous : supprimez-les vous-même si vous le souhaitez.

- **La matrice des risques** (`matrice-risques`) : un second document, à part de l'audit : pour chaque processus, la cote de risque avant et après l'IA et les validations humaines.

Version 0.4.0. Licence propriétaire, Bubble Invest. Elle s'appuie aussi sur la grille de bonnes pratiques Bubble Invest (41 points sur la forme des skills).
