# E45 — Quel intervalle de confiance pour le test final ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** le lancement. Après, on n'y change plus que les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 22/12/2026. Origine : revue critique n°5 (21/12/2026), NP-54 et FAI-48. **Statut : en attente de la validation finale de Victor.**
- **Hypothèse** : aucune. C'est un outil, à finir avant le dépôt OSF.
- **Maillon du fil rouge** : 6 (est-ce vrai sur des données jamais vues ?). **Papier** : P2, et une phrase de P1.

## Question
Quel intervalle « à 95 % » contient vraiment la bonne valeur au moins 9 fois sur 10, pour les mesures et les longueurs du test final ?

## Ce qui a déjà été vu (à déclarer)
La revue n°5 a simulé 800 mondes de 7 marchés. Pour le ciblage contre le buy & hold, l'intervalle percentile ne couvre que 77 à 90 %, car le bootstrap sous-estime la dispersion d'un facteur 1,5 environ. L'intervalle basique ne couvre que 67 à 79 %. Son code n'est pas dans le dépôt.

**Répétition d'E45 par la revue, avant validation** (transmise par Victor le 22/12/2026) : la revue a rejoué le protocole sur un entraînement lui-même simulé, avec 300 histoires par cellule. **Le choix par hypothèse et par fenêtre vient de cette répétition.** Elle a donc influencé la règle de choix et les prédictions, mais n'a lu aucun rendement réel. Ses chiffres de couverture ne m'ont pas été transmis et je ne les ai pas refaits.

## Données : simulées seulement
- **Paramètres** : entraînement 1990–2007 du S&P 500 (réserves américaines) et du DAX (à la place du CAC 40, jamais lu).
- **Trois mondes** : GARCH, GJR (ajustements d'E21) et bootstrap stationnaire de l'entraînement (blocs de 250 jours en moyenne, comme NP-35).
- **Longueurs des réserves** : 15 821 jours (1926–1984) et 12 155 (1885–1925), structures déjà gelées ; 4 850 pour le CAC 40 2008–2026, ordre de grandeur écrit sans ouvrir le fichier.
- **1 000 histoires par cellule** ; graine 20270101. **Aucun rendement de réserve ni de test n'est lu.**

## Mesures
- **H49** : CDaR 95 % (ciblage) − CDaR 95 % (buy & hold), 10 pb, t + 2.
- **H55 v2** : CDaR 95 % (deux vitesses) − CDaR 95 % (ciblage réduit), **à exposition égale**, comme dans E44.
- **H84** : Spearman entre vitesse de la baisse et effet du timing (E46), épisodes américains des deux fenêtres réunis. Un quatrième monde a une vraie relation (Spearman 0,5, 31 épisodes) : dans les trois autres, elle est presque nulle, alors qu'on l'attend forte.
- **Vraie valeur** d'une cellule : moyenne de la mesure sur ses 1 000 histoires. L'intervalle doit donc couvrir le hasard **d'une histoire à l'autre**, pas seulement celui du rééchantillonnage.

## Intervalles comparés
Chacun est essayé avec un élargissement de 1 ; 1,25 ; 1,5 ; 1,75 ; 2 ; 2,5 ou 3.

| Mesure | Famille | Construction |
|---|---|---|
| Chemin (H49, H55 v2) | percentile | blocs circulaires de 60 jours, élargi autour de son centre |
| | stationnaire | blocs de 250 jours en moyenne, élargi autour de son centre |
| | centré | estimation ± 1,96 × écart-type bootstrap (blocs de 60 jours) |
| Corrélation (H84) | percentile | épisodes rééchantillonnés, élargi autour de son centre |
| | Fisher | formule de Bonett et Wright (2000), élargie en z |

400 tirages bootstrap par histoire. L'intervalle **basique** est mesuré une fois, pour vérifier la revue ; il n'est pas éligible.

## Changements par rapport au brouillon de la revue
1. **H55 v2 à exposition égale** : c'est ainsi qu'elle entre au test final depuis E44.
2. **H84 par épisodes** : des blocs de jours n'ont pas de sens pour une corrélation entre épisodes. Fisher remplace le bootstrap stationnaire.
3. **Pas d'intervalle studentisé** pour la CDaR : il demande un bootstrap dans le bootstrap, environ 50 fois plus long. L'intervalle centré est la version simple.
4. **Facteur d'élargissement pris dans une grille**, au lieu du seul 1,5 : la règle donne une réponse même si 1,5 ne suffit pas.
5. **H73 (CAC 40)** : son intervalle de *prédiction* est un autre objet, laissé à NP-33. E45 couvre l'IC de l'écart mesuré sur le CAC 40.

## Critère de décision (fixé à l'avance)
- Les 1 000 histoires sont coupées en deux moitiés : **choix** et **contrôle**.
- **Retenu** : l'intervalle le plus court en moyenne parmi ceux qui couvrent **au moins 90 % dans tous les mondes** concernés, sur la moitié « choix ». **Sept choix séparés** : un par hypothèse et par fenêtre pour H49 et H55 v2 (2 × 3 fenêtres, 3 mondes chacun), un pour H84 (4 mondes). *Première version, avant la répétition de la revue : un seul choix pour toutes les mesures de chemin ; la pire cellule aurait alors élargi tous les intervalles.*
- **Contrôle** : sur l'autre moitié, sa pire cellule doit couvrir au moins 87,3 % (90 % moins deux erreurs types). Sinon, échec **pour cette mesure** : avenant écrit, pas de second choix improvisé.
- **Si aucun ne convient** pour une mesure : avenant écrit.
- **Conséquence** : le préenregistrement final cite les sept intervalles retenus et le tableau de couverture. Nom à employer : **« intervalle à couverture simulée d'au moins 90 % (percentile ×c) »**, avec la famille et le facteur retenus. Il ne s'appelle pas « IC à 95 % ». Aucun verdict déjà publié ne change.

## Contrôles déclarés (n'entrent pas dans le choix)
- **Monde agité** : GJR avec une volatilité multipliée par 1,5 et σ* inchangé, sur 1926–1984. La réserve contient 1929–1932, plus violent que tout l'entraînement.
- **Intervalles déjà publiés** : écart moyen sur 7 marchés liés, 2008–2026, percentile ×1 et ×1,5 et basique, pour le ciblage contre le buy & hold et pour deux vitesses contre le ciblage. Ce résultat décidera de la phrase de P1 sur l'IC basique.
- Largeurs, rapport entre écart-type bootstrap et vrai, part des histoires où l'intervalle exclut zéro.

## Variantes et nombre d'essais
**0 essai** (simulé ; compteur inchangé, 150, reste 50). **0 test** d'hypothèse.

## Prédiction
*Réécrite le 22/12/2026, après avoir lu celle de la revue : **les deux ne sont pas indépendantes**.*

| Issue | Moi | Revue n°5 |
|---|---|---|
| H49, fenêtres américaines : facteur 1 ou 1,25 | 65 % | 75 % |
| H49, CAC 40 : facteur de 1,25 à 1,75 | 65 % | 70 % |
| H55 v2 : facteur 1 | 70 % | 85 % |
| H84 : Fisher ×1 | 75 % | 80 % |
| Basique sous 82 % de couverture | 90 % | 90 % |
| Échec du contrôle ou aucun intervalle, pour au moins une des sept mesures | 15 % | — |

- **Pourquoi je suis un peu moins sûr** : le choix porte sur la pire des trois ou quatre cellules, avec 500 histoires (erreur type de 1,3 point). Un intervalle qui couvre vraiment 91 % peut donc être écarté par hasard.
- **Ma première prédiction** (22/12/2026, choix unique) : percentile simple écarté 90 % ; facteur de 1,75 ou plus 55 %. Elle ne s'applique plus, la règle a changé.

## Tests écrits avant le lancement (`tests/test_e45_intervalle_final.py`)
- **Test du test** : un intervalle correct couvre 95 % ; un bootstrap 1,5 fois trop étroit tombe à 81 % et revient à 95 % une fois élargi ×1,5.
- Le choix prend le plus court qui couvre partout, y compris dans la pire cellule ; **deux mesures aux besoins différents reçoivent deux facteurs** ; échec du contrôle signalé.
- CDaR rapide égale à celle du projet ; exposition égale ; ex æquo du bootstrap de Spearman ; graines toutes distinctes ; verrou.
- **Défaut corrigé avant le lancement** (signalé par la revue) : dans le contrôle sur 7 marchés, le bootstrap partait de la même graine que le monde simulé GARCH. Il a maintenant la sienne, avec un test.
- **Essai de durée** : 4 histoires par cellule, aucune couverture affichée. Durée du lancement estimée à 30 minutes au plus.

## Risques et biais connus
- **Mondes construits sur 1990–2007** : aucun ne contient une crise de type 1929. Le monde agité n'en donne qu'une idée.
- **La vraie valeur dépend de la longueur** (la CDaR croît avec la durée) : chaque cellule a la sienne.
- **La couverture vise 90 %** pour un intervalle annoncé à 95 % : c'est la cible de la revue, plus réaliste, à écrire en clair dans le préenregistrement.
- **H84** : les épisodes d'un seul marché sont traités comme indépendants.

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*
