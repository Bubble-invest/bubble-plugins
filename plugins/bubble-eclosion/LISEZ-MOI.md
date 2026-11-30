# Bubble Éclosion : le canal, le parcours, le Diagnostic et le relevé hebdomadaire

Cette extension ajoute à votre Claude quatre outils : le **canal** (le dossier d'échange avec Bubble Invest), le **parcours** (les étapes de l'Éclosion, dans l'ordre), le **Diagnostic** et le **relevé hebdomadaire**. Il vous pose des questions sur la façon dont votre équipe travaille, puis écrit un seul document dans votre dossier.

## Le canal et le parcours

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

Une fois par semaine, il compte ce que vos routines ont fait : combien de passages prévus, réussis, échoués ou manqués, et la cause quand quelque chose a coincé. Il ajoute quelques lignes de chiffres à un fichier de suivi, dans le dossier `03 - Routines` du dossier que vous partagez avec Bubble Invest. Ces lignes ne contiennent que des nombres et des choix dans une liste : jamais un nom, un nom de fichier, un montant ni une phrase. Il ne lit que ce dossier partagé, jamais vos conversations ni vos mails.

Il ne se lance pas tout seul : pendant la séance de clôture, vous créez une tâche planifiée et vous collez deux lignes (le fichier « Routine 5 » du dossier remis par Bubble). L'accord est donné dans votre contrat. Pour arrêter, supprimez la tâche planifiée : tout est dit dans GARDE-FOUS.md.

## Ce que vous obtenez

Du Diagnostic : un document nommé « Diagnostic - votre cabinet - date », rangé dans le dossier que vous choisissez. Rien d'autre, à part une ligne de suivi décrite dans le fichier GARDE-FOUS.

## Ce qu'il ne fait jamais

Il n'envoie rien, ne partage rien, ne déplace rien, ne supprime rien. Il travaille en brouillon. Tout est expliqué dans GARDE-FOUS.md, écrit pour que votre propre Claude puisse le relire et le confirmer.

## Comment l'utiliser

Dites à Claude : « Fais le Diagnostic de notre cabinet ». Si vous avez une fiche client Bubble, donnez-la : les questions s'y adaptent. Sinon, il le dit en une phrase et pose quatre questions pour commencer.

## Comment l'installer

**Voie principale : le lien GitHub, dans l'application.** Dans l'application Claude (Cowork), ouvrez le répertoire des extensions, choisissez « Ajouter une marketplace », collez `https://github.com/Bubble-invest/bubble-plugins`, puis activez l'extension. Aucune commande à taper. Sous Windows, Git doit être installé sur le poste : c'est un prérequis de ce lien ; sans Git, passez par le fichier zip.

**Autre voie : le fichier zip.** Bubble vous remet un fichier zip daté (son nom porte la date et une empreinte). Le propriétaire de votre organisation (l'« Owner » dans Claude) le téléverse une fois dans Cowork, dans la liste des extensions de l'organisation, puis le met à disposition de l'équipe. Aucune commande à taper, rien à installer sur les postes.

Dans les deux cas, c'est le même contenu : l'empreinte inscrite dans le fichier RELEASE-SHA256.txt est identique.

## Comment le retirer

Dans l'application, ouvrez la liste de vos extensions et retirez « bubble-eclosion » (ou, avec le zip, l'Owner la retire de la liste de l'organisation). Pour ne plus recevoir de mises à jour, retirez aussi la marketplace. Rien d'autre n'est installé sur votre poste. Vos documents restent chez vous.

## Version et licence

Version 0.3.0. Licence propriétaire, Bubble Invest : l'usage est réservé aux équipes qui ont un accord avec Bubble Invest.
