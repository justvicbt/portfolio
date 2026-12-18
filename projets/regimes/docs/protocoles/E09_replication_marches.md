# E09 — Réplication multi-marchés d'E00, E03 et E04

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 18/12/2026. Choix validés par Victor le 18/12/2026 : seuil de 3 marchés sur 4 ; test de 2008 à décembre 2026 ; périmètre complet avec H9 comme seule hypothèse principale. **Statut : en attente de la validation finale et du commit par Victor.**
- **Hypothèse principale** : H9 (le détecteur apporte plus qu'un ciblage de volatilité). **Secondaires** : H8 (placebo), H17 (règle simple), H12 et H5 (biais d'anticipation d'E00), H7 (drawdown honnête) ([registre](../hypotheses.md))
- **Pistes** : P28, P31 ; réplication demandée par H12

## Question
Les conclusions tirées du seul Nasdaq-100 tiennent-elles sur d'autres marchés ? D'abord et surtout : **le jump model n'apporte-t-il vraiment rien de plus qu'un ciblage de volatilité ?** (H9, réfutée par E04 sur le Nasdaq-100). C'est cette réponse qui décide entre le Plan F (référence simple en production) et la suite du Plan B.

## Hypothèse et prédiction
Prédiction écrite avant de lancer : **H9 réfutée sur au moins 3 marchés sur 4** (le détecteur reste un prévisionniste de volatilité). Le biais d'anticipation d'E00 (B − C) est significatif sur au moins 3 marchés (H12 non réfutée). Le placebo d'E03 est non concluant sur au moins 2 marchés, parce qu'il dépend d'un seul épisode par marché.

## Données
- `data/marches/{SPX,DAX,N225,FTSE}.csv` (Yahoo Finance, téléchargés le 18/12/2026, empreintes dans `data/SOURCES.md`, contrôle qualité dans [`qualite_marches.md`](../../resultats/donnees/qualite_marches.md)). Rendements simples = variation de la clôture.
- **Entraînement 1990-01-01 → 2007-12-31, test 2008-01-01 → 2026-12-16**, pour les 4 marchés. On prend toute la période disponible, et pas seulement la fin de septembre 2024 d'E00, pour avoir plus d'épisodes de crise.
- **Ces 4 marchés n'ont jamais été regardés** sur la période de test : c'est leur première utilisation.
- **Exclus** : le Nasdaq-100 (déjà vu trois fois, résultats dans E00, E03 et E04) et le **CAC 40, réservé au test final**.
- Hétérogénéité connue : le DAX est un indice de rendement total, les autres des indices de prix. Toutes les comparaisons se font **à l'intérieur** d'un marché.
- **Interdit** : modifier le code, les paramètres ou les critères après avoir vu un résultat d'un des 4 marchés.

## Méthode
Le code d'E00, d'E03 et d'E04 est appliqué **sans aucun changement de paramètre**, marché par marché :
- variables d'E00 (demi-vies 5, 20 et 60 jours), centrage-réduction sur l'entraînement du marché ;
- HMM gaussien à 2 états (meilleur de 10 initialisations), filtre avant ; jump model à 2 états, pénalité 50, `predict_online` ;
- signal décidé à la clôture de t, appliqué au rendement de **t+2** (D+1) pour toutes les variantes ; coût de 10 pb × |variation du poids| ; cash à 0 % ;
- concurrents d'E04 : règle 200 jours, règle 200 jours + volatilité (médiane sur 756 j), ciblage de volatilité. La cible σ* est la médiane de la volatilité estimée **sur l'entraînement de chaque marché** ; c'est la même convention qu'E04, appliquée marché par marché ;
- placebo A d'E03 (permutation des durées), 10 000 tirages par modèle et par marché, graine 20261218 ;
- variantes B d'E00 (ajustement sur l'entraînement, test décodé d'un bloc : Viterbi pour le HMM, `predict()` pour le JM), avec le même délai D+1, pour mesurer le biais d'anticipation.

## Variantes et nombre d'essais
Par marché, 11 variantes :
- E04 : règle 200 j, règle 200 j + volatilité, ciblage de volatilité, JM D+1, HMM D+1, HMM progressif, JM × ciblage de volatilité (7) ;
- E00 : JM B D+1, HMM B D+1 (2) ;
- E03 : placebo A du JM et du HMM (2).

Soit **44 variantes** sur 4 marchés. Compteur attendu : 26 → **70**. Le stress des coûts et les tailles de bloc ne comptent pas comme variantes. Le placebo B d'E03 n'est pas repris.

## Métriques
- **Principale (une seule)** : pour chaque marché, **l'écart apparié de drawdown maximal JM D+1 − ciblage de volatilité**, avec un IC à 95 % par bootstrap par blocs de 250 jours (2 000 tirages, graine 20261218). C'est la métrique et le calcul d'E04.
- Secondaires, chacune avec le critère de son expérience d'origine :
  - **H8** : part des placebos A battus sur le drawdown, JM et HMM ;
  - **H17** : écart JM D+1 − règle 200 j + volatilité (drawdown, Sharpe) ;
  - **H5/H12** : écart de Sharpe JM B − JM C (D+1 pour les deux), IC par blocs de 20 jours ; même chose pour le HMM ;
  - **H7** : drawdown du JM D+1 rapporté à celui du buy & hold ;
  - tout le tableau d'E04 par marché, à 10, 20 et 30 pb, Sharpe en blocs de 20, 60 et 120 jours.

## Critère de décision (fixé à l'avance)
**Par marché, H9** (règle d'E04, JM D+1 seul) :
- « non réfutée » si l'IC de l'écart de drawdown est entièrement > 0 ;
- « réfutée » si l'IC du drawdown **et** l'IC de l'écart de Sharpe (blocs de 20 j) contiennent zéro ou sont défavorables au JM ;
- « non concluant » sinon.

**Sur les 4 marchés** :
- **H9 non réfutée (le détecteur apporte plus que la volatilité)** si elle est « non réfutée » sur **au moins 3 marchés sur 4** ;
- **H9 réfutée (confirmé)** si elle est « réfutée » sur **au moins 3 marchés sur 4** ;
- **non concluant** sinon.

**Conséquence écrite à l'avance** : si H9 est réfutée sur au moins 3 marchés sur 4, j'écris dans `questions_ouvertes.md` une recommandation de **Plan F** (référence simple : ciblage de volatilité ou règle 200 jours, à départager), sans ajouter de régime ni de paramètre au détecteur. La décision reste à Victor.

**Secondaires**, chacune sur au moins 3 marchés sur 4 :
- H8 non réfutée si la part des placebos A battus est ≥ 95 % pour les deux modèles ; réfutée si elle est < 80 % pour les deux ; non concluant sinon ;
- H17 réfutée si le JM bat la règle 200 j + volatilité de façon significative (drawdown ou Sharpe) ; non réfutée sinon ;
- H12 non réfutée si l'IC de l'écart de Sharpe JM B − JM C est entièrement > 0 ; réfutée si ce n'est le cas que sur 0 ou 1 marché ;
- H7 non réfutée si le drawdown du JM D+1 est < 80 % de celui du buy & hold.

## Tests à écrire avant le lancement (sur données simulées)
- Le chargement d'un marché redonne `close` et des rendements identiques à ceux de `data/marches`, sans valeur nulle.
- **Garde-fou** : appliquée au Nasdaq-100 avec le découpage d'E00 (test jusqu'à 2024-09-27), la chaîne d'E09 doit redonner exactement les chiffres publiés par E04 (Sharpe et drawdown du JM D+1, du ciblage de volatilité et de la règle 200 j + volatilité). Cela vérifie que la généralisation à plusieurs marchés n'a rien changé.
- Les tests de troncature d'E04, de placebo d'E03 et d'anticipation d'E00 restent verts.

## Risques et biais connus
- **Comparaisons multiples** : 4 marchés × plusieurs hypothèses. La règle « au moins 3 marchés sur 4 » limite le risque qu'un seul marché décide, mais les IC par marché ne sont pas corrigés.
- **Paramètres d'E00 repris du Nasdaq-100** : pénalité de 50, variables. Ils ne sont pas réoptimisés par marché, ce qui est voulu. Un détecteur réglé pour le Nasdaq peut être moins bon ailleurs, et cela fait partie de ce qu'on teste.
- **Marchés corrélés** : les 4 marchés partagent 2008 et 2020. Ce ne sont pas 4 tirages indépendants.
- **IC de drawdown indicatifs et larges** (voir E04). Faible puissance, donc risque de « réfuté » par manque de signal plutôt que par absence d'effet. C'est le prix du critère « réfuté si rien n'est significatif ».
- Le cash à 0 % pénalise les stratégies qui sortent du marché, surtout quand les taux sont hauts (2023–2026).

## Résultat
*(rempli après l'expérience, le 18/12/2026 — détail : [`e09_replication.md`](../../resultats/experiences/e09_replication.md))*

- **H9 (principale) : RÉFUTÉE sur 4 marchés sur 4** (même verdict à 20 et 30 pb). Écarts de drawdown JM − ciblage de volatilité entre +1,1 et +8,8 points, avec des IC qui contiennent tous zéro (de −19,5 à +27,9) ; écarts de Sharpe entre −0,25 et +0,00, non significatifs. C'est une absence de preuve, faute de puissance, et non la preuve d'une absence d'effet.
- Secondaires : H12 non réfutée 4/4 (biais d'E00 : Sharpe +0,55 à +0,86 pour le JM) ; H8 non concluant (1 non réfutée, 1 réfutée, 2 non concluantes) ; H17 non réfutée 4/4 à 10 pb ; H7 non réfutée 4/4.
- Les trois prédictions sont confirmées.
- Conséquence prévue appliquée : recommandation de Plan F inscrite dans `questions_ouvertes.md` (D1), décision laissée à Victor.

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*

- Aucun changement de variante, de paramètre ou de critère.
- Pour réutiliser le code, `signaux_honnetes` (E03) reçoit deux paramètres optionnels (fin du test, variantes B). Avec les valeurs par défaut, E03 relancé redonne un CSV identique octet par octet.
- Relancer E04 a produit des différences de l'ordre de 1e-11 à 1e-12 sur quelques colonnes calculées (Calmar, rotation, bornes d'IC). C'est du bruit de calcul en virgule flottante d'une exécution à l'autre, sans lien avec le changement de code. Les CSV d'E04 commités ont été remis en place. **E04 n'est donc reproductible qu'à 1e-11 près, pas à l'octet.**
- H7 : le protocole ne donnait que la condition « non réfutée » sur 3 marchés sur 4. Le code applique la règle générale des secondaires (réfutée si 3 marchés sur 4 sont réfutés, non concluant sinon). Sans effet ici : 4 sur 4 non réfutée.
