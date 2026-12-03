# Étape 5 : les missions et les routines

À quoi elle sert : faire faire à Claude, seul et à heure fixe, ce qui est répétitif, avec votre accord et une trace.

Ce que vous faites avec le client :
1. Lisez `03 - Routines` : les fichiers de routine déposés par Bubble Invest, le registre s'il existe. Dites ce que vous trouvez. La routine de tri des mails du matin fait partie de l'ensemble du premier jour : proposez-la d'abord. Les besoins que la fiche client marque comme urgents passent en premier.
2. Pour chaque mission retenue, une fiche de huit champs, rangée dans `03 - Routines` :
   1. **Mandat servi** : la base qu'elle entretient, en une phrase.
   2. **Mission** : l'entrée, la transformation, la sortie.
   3. **Skill utilisé** : son nom et sa version.
   4. **Déclenchement** : sa ligne dans le registre, une heure ou un événement.
   5. **Requêtes aux autres missions** : le motif, les champs minimum, les droits.
   6. **Validation humaine** : qui valide, et qui est responsable.
   7. **Preuve du dernier test** : la date, le résultat, le blocage.
   8. **Statut** : existant vérifié, à vérifier, en construction ou à construire.
3. Avec plus de deux routines, tenez le registre des routines et une seule tâche planifiée qui le lit.
4. Les routines sont installées avec le client, une par une, sur un oui explicite, jamais en silence. L'extension ne crée aucune tâche planifiée elle-même : c'est le client qui crée la tâche dans son Claude, avec vous, et chaque tâche est inscrite dans la liste du registre, avec la façon de la retirer. Tout commence en essai, sur des données FICTIF ; l'usage réel vient seulement sur le oui du client.

Le relevé hebdomadaire pour Bubble (skill `releve-hebdo`) est une routine comme les autres : elle n'est proposée qu'avec l'accord du client, donné dans son contrat avec Bubble Invest, après avoir été annoncée à l'étape 1 ; il peut la retirer quand il veut. Son fichier ne porte aucune ligne de consentement.

Page de suivi : ajoutez à la section « Routines » de `00 - Salle des machines.md` une ligne par routine (source : son fichier dans `03 - Routines`) et à la section « Missions » une ligne par fiche de mission, puis lancez `verifier_canal.py salle`.

Terminé quand : chaque mission retenue a sa fiche de huit champs, et une journée complète a tourné sur des données fictives avant tout usage réel. Chaque routine retenue a un fichier dans `03 - Routines`, figure dans la liste du registre, a tourné une première fois à la demande, lancée par le client, et la ligne de verdict de ce passage a été lue (pas seulement « terminé »), avec la mention « premier passage vérifié le AAAA-MM-JJ » à sa ligne de la page de suivi. Le client sait la retirer. La page de suivi `00 - Salle des machines.md` montre chaque routine et chaque mission (`verifier_canal.py salle` répond « OK »). Montrez la liste et chaque ligne de verdict.

Ligne du Fil : `Parcours : étape 5 terminée - missions et routines`.
