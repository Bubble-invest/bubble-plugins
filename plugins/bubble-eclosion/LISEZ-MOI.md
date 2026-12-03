# Bubble Éclosion : les neuf outils de l'Éclosion

Cette extension ajoute à votre Claude neuf outils : le **canal** (le dossier d'échange avec Bubble Invest), le **parcours** (les étapes de l'Éclosion, dans l'ordre), le **Diagnostic**, le **relevé hebdomadaire**, la **relecture indépendante**, les **souhaits**, la **recette**, le **suivi des routines** et la **salle des machines**. Le Diagnostic vous pose des questions sur la façon dont votre équipe travaille, puis écrit un seul document dans votre dossier.

## Relire, clôturer, suivre, visualiser

- **La relecture indépendante** (`revue-independante`) : une seconde lecture d'une skill, d'une routine, d'une fiche de mission, d'un mandat ou d'un livrable, à partir des fichiers seulement, avec une liste de contrôle par objet et une liste de risques par phase.
- **Les souhaits** (`souhaits`) : le premier travail. Votre Claude vous fait remplir une page de questions dans votre propre compte (vos usages d'abord, vos souhaits ensuite, le détail de chacun), puis, après votre oui, note la liste dans le dossier d'échange, dans la forme de la fiche client. Seul, ou en séance avec nous.
- **La recette** (`recette`) : lance chaque contrôle « Terminé quand » des jalons posés par Bubble, signale ce qui reste « en essai » et les pièces qui cesseraient de marcher sans l'extension, puis écrit un mémo de clôture.
- **Le suivi des routines** (`suivi-routines`) : en lecture seule, dit quelles routines ont échoué, lesquelles attendent trop, lesquelles ont deux horaires. Elle lit le dernier verdict, pas le mot « terminé ».
- **La salle des machines** (`salle-des-machines`) : rend la page de suivi du dossier en une page visuelle, avec ses lacunes. Les fichiers du dossier font foi.

## Le canal et le parcours

Le dossier d'échange est aussi appelé « dossier partagé » ou « canal » : c'est le même dossier, et nous n'employons pas d'autre nom.

- **Le canal** (`canal`) : l'étape 1. Il crée, dans un dossier que vous choisissez, le dossier d'échange avec Bubble Invest : un Fil à la racine, neuf dossiers numérotés (dont `08 - Exemples`, pour vos vrais exemples d'entrée et de sortie attendue) et le Fil de chacun, avec en haut du Fil de la racine un bloc qui rappelle les garde-fous. Il demande votre oui avant de créer quoi que ce soit, et il ne partage rien : vous partagez le dossier vous-même, quand vous le décidez.
- **Le parcours** (`parcours`) : six étapes dans un ordre fixe (canal, Diagnostic, connecteurs, skills, missions et routines, mandat et garde-fous), une étape à la fois. Chaque étape a un contrôle « Terminé quand » et une ligne datée dans le Fil ; on passe à la suivante seulement sur votre oui. Le parcours reprend là où le Fil s'est arrêté.
- **La fiche client** : Bubble Invest la dépose à la racine du canal (`00 - Fiche client Bubble.md`). Vous ne l'écrivez pas. Sans elle, le Diagnostic travaille en mode générique.

## Ce que fait le Diagnostic

Il avance en cinq parties, dans cet ordre, et vous demande votre accord entre chaque partie :

1. **Cartographie** : qui fait quoi, avec quels outils, où l'on perd du temps (un tableau et un schéma).
2. **Besoins** : ce qui vous aiderait vraiment.
3. **Notation Bubble** : cinq axes, de 0 à 3. Chaque note s'appuie sur une preuve que vous avez donnée. Sans preuve, l'axe est marqué « non évalué ».
4. **Risques avant et après l'IA** : pour chaque processus, ce qui pourrait mal tourner aujourd'hui, et ce que l'IA change.
5. **Priorités** : de trois à sept pistes, classées par intérêt et par effort.

## Le relevé hebdomadaire

Une fois par semaine, il compte ce que vos routines ont fait : combien de passages prévus, réussis, échoués ou manqués, et la cause quand quelque chose a coincé. Il ajoute quelques lignes de chiffres à un fichier de suivi, dans le dossier `03 - Routines` du dossier d'échange. Ces lignes ne contiennent que des nombres et des choix dans une liste : jamais un nom, un nom de fichier, un montant ni une phrase. Il ne lit que ce dossier d'échange, jamais vos conversations ni vos mails.

Il ne se lance pas tout seul : à l'étape 5 du parcours (missions et routines), comme pour toute routine, vous créez une tâche planifiée et vous collez deux lignes (le fichier « Routine 5 » du dossier remis par Bubble). L'accord est donné dans votre contrat. Pour arrêter, supprimez la tâche planifiée : tout est dit dans GARDE-FOUS.md.

## Ce que vous obtenez

Du Diagnostic : un document nommé « Diagnostic - votre cabinet - date », rangé dans le dossier que vous choisissez. Rien d'autre, à part une ligne de suivi décrite dans le fichier GARDE-FOUS.

## Ce qu'il ne fait jamais

Il n'envoie rien, ne partage rien, ne déplace rien, ne supprime rien. Il travaille en brouillon. Tout est expliqué dans GARDE-FOUS.md, écrit pour que votre propre Claude puisse le relire et le confirmer.

## Vos traces : les garder, les retirer

Une ligne de trace est écrite dans le fichier « Traces-Bubble » : par le Diagnostic, dans le dossier où il écrit son document, et par le relevé hebdomadaire, dans `03 - Routines`. Ces traces restent chez vous, dans votre dossier. Quand ce dossier est partagé avec nous, nous les lisons là, dans le cadre de votre abonnement ; nous ne les copions pas ailleurs (c'est ce que dit GARDE-FOUS.md).

Pour les retirer, c'est vous qui décidez : vous pouvez supprimer une ligne, ou le fichier, dans votre dossier, quand vous voulez. Aucune extension ne supprime rien à votre place. Pour ne plus en produire, ne lancez plus le Diagnostic et supprimez la tâche planifiée du relevé hebdomadaire. Si une trace vous paraît fausse, ou ne devrait pas être là, dites-le dans une note de `04 - Échanges et problèmes` : c'est le même geste que pour tout problème, et vous décidez qui vous prévenez.

## Comment l'utiliser

Dites à Claude : « Fais le Diagnostic de notre cabinet ». Si vous avez une fiche client Bubble, donnez-la : les questions s'y adaptent. Sinon, il le dit en une phrase et pose quatre questions pour commencer.

## Comment l'installer

**Voie principale : le lien GitHub, dans l'application.** Dans l'application Claude (Cowork), ouvrez le répertoire des extensions, choisissez « Ajouter une marketplace », collez `https://github.com/Bubble-invest/bubble-plugins`, puis activez l'extension. Aucune commande à taper. Sous Windows, Git doit être installé sur le poste : c'est un prérequis de ce lien ; sans Git, passez par le fichier zip.

**Autre voie : le fichier zip.** Bubble vous remet un fichier zip daté (son nom porte la date et une empreinte). Le propriétaire de votre organisation (l'« Owner » dans Claude) le téléverse une fois dans Cowork, dans la liste des extensions de l'organisation, puis le met à disposition de l'équipe. Aucune commande à taper, rien à installer sur les postes.

Dans les deux cas, c'est le même contenu : l'empreinte inscrite dans le fichier RELEASE-SHA256.txt est identique.

## Comment le retirer

Dans l'application, ouvrez la liste de vos extensions et retirez « bubble-eclosion » (ou, avec le zip, l'Owner la retire de la liste de l'organisation). Pour ne plus recevoir de mises à jour, retirez aussi la marketplace. Rien d'autre n'est installé sur votre poste. Vos documents restent chez vous.

## Si nous arrêtons de travailler ensemble

Ce qui reste : tout ce qui est dans votre dossier d'échange (vos documents, vos notes, vos traces) est à vous et reste chez vous. Ce qui s'arrête : le partage du dossier, que vous retirez vous-même quand vous le décidez ; les mises à jour de l'extension, si vous retirez la marketplace ; la tâche planifiée du relevé hebdomadaire, que vous supprimez. Vos traces restent dans votre dossier, et nous ne les copions pas ailleurs : vous les gardez ou vous les supprimez, comme dit plus haut. Pour retirer l'extension elle-même, voir « Comment le retirer ».

## Version et licence

Version 0.3.1. Licence propriétaire, Bubble Invest : l'usage est réservé aux équipes qui ont un accord avec Bubble Invest.
