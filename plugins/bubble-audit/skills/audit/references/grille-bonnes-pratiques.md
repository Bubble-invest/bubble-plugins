# Grille de revue des skills Claude (bonnes pratiques Anthropic)

**Sommaire** : A. En-tête · B. Concision · C. Découpage en fichiers · D. Degré de liberté · E. Scripts · F. Déroulé et vérifications · G. Exemples · H. Tests · I. Sécurité et confiance · Limites et évolutions


Grille neutre de relecture de skills Claude (41 points), établie par Bubble Invest le 25/11/2026. Chaque point vient d'une source officielle Anthropic, lue le 25/11/2026.

**Sources (abréviations utilisées dans la grille)**
- **[BP]** Skill authoring best practices : https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices (l'ancienne adresse docs.claude.com redirige ici)
- **[OV]** Agent Skills, overview : https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- **[CC]** Skills dans Claude Code : https://code.claude.com/docs/en/skills
- **[SC]** Skill `skill-creator` d'Anthropic (texte lu via l'outil Skill ; publié dans https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator, lien donné par [CC])

Le dépôt public https://github.com/anthropics/skills n'a pas été utilisé : il ne contient que des exemples, aucune règle en plus.

**Mode d'emploi** : pour chaque skill, cocher OK / À revoir / Sans objet. « Skill » = un dossier avec un fichier `SKILL.md` (instructions) et, si besoin, des fichiers annexes. « Frontmatter » = l'en-tête entre `---` en haut du `SKILL.md` (nom, description).

---

## A. En-tête : nom, description, déclenchement

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| A1 | Le `name` fait 64 caractères au plus, en minuscules, chiffres et tirets seulement, sans les mots « anthropic » ni « claude », sans balise `<...>`. | Sinon le skill est refusé au chargement ou à l'envoi. | [BP], [OV] |
| A2 | Le nom dit l'activité (ex. `analyse-factures`, `redaction-compte-rendu`), pas un mot vague (`outils`, `aide`, `documents`) ; même logique de nommage sur tous les skills d'un même ensemble. | Un nom clair aide à retrouver et distinguer les skills. | [BP] |
| A3 | La `description` existe, fait 1 024 caractères au plus, sans balise `<...>`. | Limite technique de la plateforme. | [BP], [OV] |
| A4 | La description dit **ce que fait** le skill **et quand l'utiliser** (mots que l'utilisateur dirait vraiment : « compte rendu », « relance », « tableau de bord »...). | Claude choisit le skill uniquement sur cette description, parmi parfois plus de 100. | [BP], [OV], [CC] |
| A5 | La description est écrite à la 3e personne (« Analyse les factures... »), pas « Je peux vous aider » ni « Vous pouvez utiliser ». | Elle est insérée dans les instructions de Claude ; un point de vue incohérent gêne le choix du skill. | [BP] |
| A6 | Tout le « quand l'utiliser » est dans la description, pas dans le corps du fichier ; la description est un peu « insistante » (cas où l'utilisateur ne nomme pas le skill). | Le corps n'est lu qu'après le déclenchement ; Claude a tendance à sous-utiliser les skills. | [SC] |
| A7 | Le cas d'usage principal est en tête de description. | Dans Claude Code, une description trop longue est coupée (1 536 caractères avec `when_to_use`, et moins si beaucoup de skills). | [CC] |
| A8 | Pour Cowork / claude.ai : l'en-tête ne contient que `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. | Tout autre champ provoque une erreur à l'envoi hors Claude Code. | [CC] |

## B. Concision et taille du SKILL.md

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| B1 | Le corps du `SKILL.md` fait moins de 500 lignes. | Au-delà, la qualité baisse ; il faut découper. | [BP], [CC], [SC] |
| B2 | Pas d'explication de ce que Claude sait déjà (ce qu'est un tableur, un ratio, un PDF...). Seul le savoir propre à l'organisation est écrit. | Chaque mot occupe la mémoire de travail de Claude, partagée avec la conversation. | [BP] |
| B3 | Les règles les plus importantes sont en haut du fichier. | Après une compaction de la conversation, seul le début d'un skill peut être conservé. | [CC] |
| B4 | Une seule façon de faire par défaut, avec au plus une alternative motivée (pas « vous pouvez utiliser A, ou B, ou C... »). | Trop de choix embrouille Claude. | [BP] |

## C. Découpage en fichiers (« divulgation progressive »)

*Divulgation progressive : Claude lit d'abord le nom et la description, puis le `SKILL.md`, puis les fichiers annexes seulement s'il en a besoin.*

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| C1 | Le contenu long (référentiels, listes de critères, modèles de rapport) est dans des fichiers annexes, avec dans le `SKILL.md` un lien et **quand** les lire. | Les fichiers non lus ne coûtent rien ; Claude ne charge que ce qui sert. | [BP], [OV], [SC] |
| C2 | Tous les fichiers annexes sont liés **directement** depuis le `SKILL.md` (un seul niveau, pas de fichier qui renvoie vers un autre fichier). | Sur des renvois en cascade, Claude peut ne lire qu'un extrait et manquer l'information. | [BP] |
| C3 | Un fichier annexe de plus de 100 lignes commence par une table des matières. | Claude voit tout le contenu disponible même s'il ne lit que le début. | [BP] ([SC] dit plus de 300 lignes) |
| C4 | Les fichiers ont des noms parlants (`criteres-qualite.md`, pas `doc2.md`) et sont rangés par thème (ex. `reference/clients.md`, `reference/fournisseurs.md`). | Claude navigue le dossier comme un explorateur de fichiers. | [BP] |

## D. Degré de liberté

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| D1 | Le niveau de précision suit le risque : consignes générales quand plusieurs approches sont valables (ex. commenter un document) ; étapes ou commandes exactes quand l'opération est fragile ou doit être identique à chaque fois (ex. calcul réglementaire, format imposé). | Trop de rigidité bride Claude sur les tâches de jugement ; trop de liberté crée des erreurs sur les tâches fragiles. | [BP] |
| D2 | Les consignes expliquent le **pourquoi** plutôt qu'une suite de « TOUJOURS / JAMAIS » en majuscules. | Claude applique mieux une règle dont il comprend la raison, y compris dans les cas non prévus. | [SC] |
| D3 | Un même mot désigne toujours la même chose (pas « client », « compte », « dossier » pour une seule notion). | Des termes changeants rendent les consignes ambiguës. | [BP] |
| D4 | Aucune information datée qui deviendra fausse (« avant mars 2026, utiliser... ») ; l'ancien est dans une section « anciennes méthodes ». | Le skill reste juste dans le temps. | [BP] |

## E. Scripts (si le skill contient du code)

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| E1 | Les opérations répétitives ou qui doivent être exactes (calculs, contrôles) sont faites par un script fourni, pas réécrites par Claude à chaque fois. | Un script fourni est plus fiable, plus rapide et ne charge que son résultat. | [BP], [OV], [SC] |
| E2 | Le texte dit clairement s'il faut **exécuter** le script ou le **lire** comme référence. | Sinon Claude peut charger le code inutilement ou ne pas le lancer. | [BP] |
| E3 | Les scripts gèrent eux-mêmes les erreurs prévisibles (fichier absent, accès refusé) avec un message utile. | Ne pas laisser Claude deviner quoi faire après un plantage. | [BP] |
| E4 | Aucune valeur « magique » : chaque seuil ou paramètre (ex. un taux, un délai, un plafond) a un commentaire qui le justifie. | Si l'auteur ne sait pas pourquoi 47, Claude non plus. | [BP] |
| E5 | Les chemins utilisent `/` et non `\`. | Les chemins Windows cassent sur les autres systèmes. | [BP] |
| E6 | Les bibliothèques nécessaires sont listées, et leur disponibilité vérifiée sur la plateforme visée. | Sur l'API, on ne peut pas ajouter de paquets ; sur claude.ai, l'accès à internet dépend des réglages admin. | [BP], [OV] |
| E7 | Les outils MCP (connecteurs) sont nommés en entier : `Serveur:outil` (ex. `Drive:search`). | Sans le préfixe, Claude peut ne pas trouver l'outil quand plusieurs connecteurs sont branchés. | [BP] |

## F. Déroulé et boucles de vérification

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| F1 | Une tâche complexe est découpée en étapes numérotées, avec une liste à cocher que Claude peut recopier et suivre. | Évite qu'une étape de contrôle soit sautée. | [BP] |
| F2 | Les tâches où la qualité compte ont une boucle « vérifier → corriger → revérifier » (par script ou par grille de relecture). | Améliore nettement la qualité du résultat. | [BP] |
| F3 | Pour les opérations en masse, destructrices ou à fort enjeu : un plan intermédiaire (ex. un fichier de changements) est vérifié avant d'être appliqué. | Les erreurs sont attrapées avant de toucher aux originaux. | [BP] |

## G. Exemples et modèles

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| G1 | Si le format de sortie compte, un modèle est fourni, avec le bon niveau de rigueur (« utiliser exactement » ou « format par défaut, à adapter »). | Claude reproduit fidèlement un modèle explicite. | [BP], [SC] |
| G2 | Les exemples sont concrets (une vraie paire entrée → sortie), pas abstraits. | Un exemple montre le style attendu mieux qu'une description. | [BP] |

## H. Tests et usage réel

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| H1 | Au moins 3 cas de test réalistes existent pour le skill (demandes qu'un utilisateur taperait vraiment). | Les tests sont la seule mesure fiable de l'efficacité d'un skill. | [BP], [SC] |
| H2 | Le résultat a été comparé **avec et sans** le skill. | Prouve que le skill apporte quelque chose. | [BP], [SC], [CC] |
| H3 | Le déclenchement a été testé : des demandes qui doivent lancer le skill, et des demandes proches qui ne doivent pas le lancer. | Une description trop large ou trop étroite est l'échec le plus fréquent. | [SC], [CC] |
| H4 | Le skill a été testé avec les modèles réellement utilisés par l'équipe (ex. Haiku a besoin de plus de détails qu'Opus). | L'efficacité dépend du modèle. | [BP] |
| H5 | Le skill a été essayé sur de vraies tâches, et ajusté selon ce que Claude a fait (fichiers jamais lus, liens ignorés, consignes oubliées). | On corrige sur un comportement observé, pas sur des suppositions. | [BP] |

## I. Sécurité et confiance

| # | À vérifier | Pourquoi | Source |
|---|---|---|---|
| I1 | Tous les fichiers du skill (texte, scripts, images) ont été relus : aucun accès à internet, accès fichier ou action sans rapport avec le but annoncé. | Un skill peut déclencher des outils et du code ; il se relit avec la même prudence qu'un logiciel ajouté sur le poste. | [OV], [SC] |
| I2 | Si le skill va chercher des données sur des URL externes, le risque est identifié (ce contenu pourrait contenir des instructions malveillantes). | Une source externe peut changer ou être compromise. | [OV] |
| I3 | Le skill qui touche des données sensibles (clients, données personnelles ou financières) ne les envoie vers aucun système extérieur non prévu. | Risque de fuite de données. | [OV] |
| I4 | Dans Claude Code, `allowed-tools` n'autorise que le strict nécessaire. | Il pré-autorise des outils sans demander à l'utilisateur. | [CC] |

---

## Limites et évolutions

- **Longueur de la description** : 1 024 caractères maximum selon [BP]/[OV] (API, claude.ai) ; Claude Code coupe l'affichage à 1 536 caractères (description + `when_to_use`) et peut en couper davantage quand beaucoup de skills sont installés. Viser 1 024 pour être valable partout.
- **Champ `name`** : obligatoire selon [BP]/[OV] ; facultatif dans Claude Code (le nom du dossier sert alors) [CC]. Le garder pour Cowork.
- **Champs d'en-tête** : Claude Code accepte des champs en plus (`when_to_use`, `context`, `model`, `paths`...) qui font échouer l'envoi sur claude.ai/Cowork [CC]. À vérifier selon l'endroit où les skills tournent.
- **Table des matières** : 100 lignes selon [BP], 300 selon [SC]. La grille retient 100 (règle officielle publiée).
- **Environnement** : l'accès à internet et l'ajout de paquets varient selon la surface (API sans internet ; claude.ai selon réglages admin ; Claude Code accès complet) [OV]. Les skills ne se synchronisent pas d'une surface à l'autre.
- **Tests** : [BP] dit qu'il n'existe pas d'outil intégré ; [CC] décrit désormais le plugin skill-creator et `claude plugin eval`, réservés à Claude Code. Ces outils évoluent vite (numéros de version cités dans [CC]).
- **Noms de modèles** (Haiku, Sonnet, Opus) cités par [BP] : la liste change avec les versions ; tester avec ceux réellement utilisés.
- Tout ceci reflète les pages lues le 25/11/2026 ; à revérifier avant une nouvelle revue.
