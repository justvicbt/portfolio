# E43 — La règle simple est-elle difficile à battre, et en combien d'années le saurait-on ?

*Brouillon du 24/12/2026, **sans code ni calcul**. Le code du projet est gelé jusqu'à la fin du test final ([E15](E15_test_final.md)). La puissance et les points **[À TRANCHER]** seront réglés après, avant la validation.*

- **Origine** : revue n°5, NP-51 et FAI-55, sur le modèle de DeMiguel, Garlappi et Uppal (2009). **Papier** : P1 ou P2. **Maillon du fil rouge** : 5.
- **Statut : brouillon, pas à valider.**
- **Hypothèse** : **H81** ([registre](../hypotheses.md)) : *à exposition égale, aucun des quatre raffinements (JM × ciblage, Wang-Yan, Bongaerts, deux vitesses) ne sort le ciblage standard de l'ensemble de confiance à 90 %.*

## Question
Quatre expériences ont donné quatre « non démontrée ». Que peut-on dire des cinq stratégies ensemble, et combien d'années faudrait-il pour les départager ?

## Ce qui a déjà été vu
**Tout, ou presque** : les cinq stratégies ont été évaluées sur ces marchés et cette période.

| Raffinement | Écart de CDaR avec le ciblage | Exposition égale ? |
|---|---|---|
| JM × ciblage (E14, 8 marchés, jusqu'en 2024) | +6,7 points [−2,4 ; +21,8] | non |
| Deux vitesses (E20, E44) | +5,1 brut ; **+0,1** [−8,2 ; +4,1] | oui, dans E44 |
| Wang-Yan (E22, E44) | +2,4 brut ; **+1,6** [−2,1 ; +7,7] | oui, dans E44 |
| Bongaerts (E22) | −1,9 point | non |

E43 résume donc des données connues. Elle ne peut rien découvrir.

## Partie (a) : ensemble de confiance, sur données déjà vues
- **Données** : 7 marchés (Nasdaq-100 retiré), à partir de 2008, calendrier commun, 10 pb. Réserves non chargées.
- **Exposition égale** : chaque stratégie est multipliée, marché par marché, par une constante qui ramène son exposition moyenne à la plus basse des cinq. Ces constantes lisent toute la fenêtre : ce sont des comparateurs, pas des stratégies (comme E44).
- **Mesure unique** : CDaR à 95 %, moyenne des 7 marchés à poids égaux.
- **Procédure** : ensemble de confiance de Hansen, Lunde et Nason (2011) à 90 %, statistique du maximum, élimination pas à pas ; blocs circulaires de 60 jours, mêmes jours pour tous les marchés, 2 000 tirages.
- **Adaptation à déclarer** : la procédure d'origine compare des pertes moyennes. La CDaR dépend du chemin : c'est la CDaR elle-même qui est rééchantillonnée. Son taux d'erreur doit être vérifié sur simulé avant le lancement.

**[À TRANCHER]**
1. JM × ciblage : ses positions publiées ne couvrent pas les 7 marchés jusqu'à fin 2026. Fenêtre commune plus courte, ou positions prolongées ?
2. Simulateur : celui d'[E45c](E45c_simulateur_final.md), avec les 7 marchés liés.

## Partie (b) : horizon de détectabilité, sur simulé
Combien d'années de 7 marchés faut-il pour voir un avantage vrai de **3 points de CDaR**, à exposition égale, avec **80 %** de puissance ? Longueurs de 10, 20, 40, 80 et 160 ans ; mondes GARCH, GJR et bootstrap ; la pire des trois réponses est publiée. **C'est la partie utile** : elle dit ce que personne ne peut savoir avec l'historique disponible.

## Critère de décision (fixé à l'avance)
- **H81 non réfutée** si le ciblage standard reste dans l'ensemble à 90 %. **Réfutée** s'il en sort.
- **Phrase imposée dans le premier cas** : « l'historique ne permet pas de départager ces règles ; ce n'est pas une preuve qu'elles se valent », suivie de l'horizon de (b).
- Si l'ensemble écarte un raffinement, il est nommé, sans autre conclusion.

## Puissance
*(à calculer après le test final, sur l'entraînement et sur simulé)* : taux de sortie à tort du ciblage, et avantage qu'un raffinement devrait avoir pour l'en sortir.

## Variantes et nombre d'essais
**1 essai** (D14 : une statistique conjointe sur un univers fixé d'avance) et **1 test** (H81). Partie (b) : 0 essai. Compteurs à relever au moment de la validation.

## Prédiction
| Issue | Moi |
|---|---|
| Le ciblage standard reste dans l'ensemble | 92 % |
| Les cinq stratégies restent | 80 % |
| Horizon de (b) de plus de 40 ans | 75 % |

La revue n°5 attend aussi que les cinq restent, sans donner de probabilité.

## Tests à écrire avant le lancement
- **Test du test** : un raffinement fabriqué, nettement meilleur, sort le ciblage de l'ensemble ; cinq copies bruitées y restent toutes à peu près 9 fois sur 10.
- Expositions égalisées ; positions reprises d'E10, E20 et E22 et retrouvées à 1e-9 ; mêmes jours tirés pour tous les marchés ; verrou.

## Risques et biais connus
- **Un ensemble large veut dire « peu d'information »**, pas « équivalence ».
- Crises communes aux 7 marchés : bien moins de 7 marchés indépendants.
- Wang-Yan et Bongaerts sont mensuelles, les autres quotidiennes.

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*
