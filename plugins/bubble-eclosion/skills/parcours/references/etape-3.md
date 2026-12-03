# Étape 3 : les connecteurs

À quoi elle sert : relier Claude aux outils que l'équipe utilise vraiment, en commençant par la lecture.

Ce que vous faites avec le client : partir des outils notés dans le Diagnostic. Pour chacun, dire en une phrase ce que Claude pourra lire, et ce qu'il ne pourra pas faire. Proposer 2 ou 3 options (lecture seule, brouillons seulement, autre) et recommander la plus prudente. Le client active lui-même chaque connecteur dans ses réglages ; vous ne demandez jamais un mot de passe ni un code.

Pour chaque outil du Diagnostic, dites aussi au client une raison, en une phrase : pourquoi il est gardé ou pourquoi il est écarté. Après son oui, ajoutez au Fil, avec la ligne de l'étape, une ligne par outil : `AAAA-MM-JJ | client | Connecteur <nom de l'outil> : gardé, <raison> | -` (ou « écarté »). Seulement le nom de l'outil et la raison en quelques mots : jamais un identifiant, une adresse, un nom de compte, un mot de passe ni un code. Aucune note n'est écrite dans `04 - Échanges et problèmes` pour cela : ce dossier ne reçoit que les problèmes.

Ne rédigez pas le mandat ici : notez seulement ce que le client accepte de lire ou d'écrire.

Page de suivi : ajoutez à la section « Connecteurs » de `00 - Salle des machines.md` une ligne par accès retenu (statut « en essai » ou « actif », source : le Fil ou la note qui le prouve), puis lancez `verifier_canal.py salle`.

Terminé quand : pour chaque accès, une personne côté client en est responsable et l'accès répond, puis ses limites ont été essayées une à une : écrire, télécharger une pièce jointe, taille maximale d'un fichier. Le client a vu le résultat de chaque essai. Montrez ce qui a été lu, sans recopier de données sur ses clients. la page de suivi `00 - Salle des machines.md` montre chaque accès (`verifier_canal.py salle` répond « OK »). La liste des accès actifs est la même liste que celle des accès convenus avec le client : montrez les deux côte à côte (les accès actifs sont les lignes de la section « Connecteurs » dont le statut est « actif », les accès convenus sont ceux que le client a choisis plus haut). Un accès en trop (actif, mais pas convenu) ou un accès manquant (convenu, mais pas actif) : l'étape n'est pas terminée, vous dites l'écart, et vous ne retirez rien vous-même : c'est le client qui active ou retire un accès dans ses réglages. Chaque accès gardé ou écarté a sa raison, notée au Fil comme ci-dessus. Si un essai échoue trois fois, proposez d'en faire une note dans `04 - Échanges et problèmes`.

Ligne du Fil : `Parcours : étape 3 terminée - connecteurs`.
