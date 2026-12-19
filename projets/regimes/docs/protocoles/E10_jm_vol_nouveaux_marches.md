# E10 — Le JM ajoute-t-il quelque chose au ciblage de volatilité ? (3 marchés jamais vus)

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 19/12/2026. Choix de Victor du 19/12/2026 : test principal sur 3 marchés jamais vus, avec les 5 marchés déjà vus en secondaire ; règle de H9 ; variantes ciblage de vol, JM × vol et JM D+1 ; conclusion à 2 marchés sur 3. **Statut : validé par Victor le 19/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `d2058f4`, seule cette ligne a changé).
- **Hypothèse testée** : **H47** ([registre](../hypotheses.md)) : *le JM ajoute une réduction de drawdown par-dessus le ciblage de volatilité (JM × vol contre vol seul).*
- **Piste** : R32 ([pistes](../pistes.md)), dans le cadre de la décision D1 (Plan F : le ciblage de volatilité est la référence).

## Question
Le JM seul ne fait pas mieux que le ciblage de volatilité (H9 réfutée sur 5 marchés). Mais multiplier la position du ciblage de volatilité par le signal du JM (sortir du marché en régime baissier) réduit-il le drawdown de façon mesurable **par-dessus** la volatilité, sur des marchés jamais regardés ?

## Hypothèse et prédiction
- **Ce qui est déjà connu (et ne peut plus être testé à l'aveugle)** : sur les 5 marchés d'E04 et d'E09, le JM × vol a été calculé en estimation ponctuelle. Contre le ciblage de vol seul, il réduit le drawdown de +1,6 à +7,9 points et perd de 0,00 à 0,26 de Sharpe. Aucun IC apparié n'a été calculé.
- **Prédiction : H47 réfutée sur au moins 2 marchés sur 3**, selon la règle de H9 : un gain de drawdown de quelques points, avec un IC qui contient zéro, et un écart de Sharpe négatif ou nul. Les IC de drawdown d'E09 faisaient ±15 à 20 points : un gain de 2 à 8 points ne peut pas être significatif avec cette puissance.
- **Conséquence écrite d'avance** : si H47 est réfutée, le ciblage de volatilité seul reste la stratégie du Plan F et le détecteur n'entre pas dans le forward test. Si elle n'est pas réfutée sur 2 marchés sur 3, le JM × vol devient candidat au forward test à côté du ciblage de vol seul, et le résultat sera traité comme une surprise à examiner avant d'y croire.

## Données
- **Marchés principaux, jamais regardés** : Hang Seng (`^HSI`), S&P/TSX composite (`^GSPTSE`), SMI (`^SSMI`). Yahoo, API « chart », téléchargés le 19/12/2026 avec `python -m experiences.marches`. Seule leur structure a été contrôlée (`resultats/donnees/qualite_marches.md`) : aucun rendement de stratégie ni de période de test n'a été calculé.
  - Hang Seng : depuis le 31/12/1986, 252 nuls retirés, 23 trous de plus de 5 jours (Nouvel An lunaire, typhons), 2 rendements de plus de 20 % (19/10/1987 et 05/06/1989, réels et avant l'entraînement).
  - TSX : depuis le 02/01/1985, rien à signaler.
  - SMI : depuis le **09/11/1990** seulement. Son entraînement commence donc 10 mois plus tard que les autres.
  - Les trois sont des indices de prix, sans dividendes.
- **Marchés secondaires, déjà vus** : Nasdaq-100 (test 2008-01-01 → 2024-09-27), S&P 500, DAX, Nikkei 225, FTSE 100 (test 2008-01-01 → 2026-12-16).
- **Découpage** : entraînement de 1990 (ou du début des données) à 2007, test du 2008-01-01 au 2026-12-16, comme E09.
- **Le CAC 40 reste réservé au test final** et n'est pas chargé.
- **Interdit** : calculer quoi que ce soit sur la période de test des 3 nouveaux marchés avant la validation ; regarder ou écrire d'autres variantes que celles listées ci-dessous ; changer la pénalité, la cible de vol ou le critère après avoir vu un résultat.

## Méthode
- **Code d'E09 sans aucun changement de paramètre** (`e09_replication.poids`) :
  - **3 · Ciblage de volatilité** : `min(1, σ*/σ̂)`, σ̂ = vol EWM (span 20), σ* = médiane d'entraînement du marché.
  - **4 · JM D+1** : jump model (pénalité 50, la valeur d'E00), ajusté sur l'entraînement, lu en ligne (`predict_online`), investi en régime haussier.
  - **7 · JM × ciblage de volatilité** : produit des deux positions.
  - Décision à la clôture de t, exécution sur le rendement de t+2 (`appliquer`). Cash à 0 %.
- `poids` calcule aussi les autres variantes d'E04 et d'E09 : le script n'en extrait que les 3 ci-dessus et le buy & hold, et n'écrit rien d'autre.
- **Coûts** : 10 pb × |Δposition| ; stress ×2 et ×3 rapportés.
- **Garde-fou** : sur les 5 marchés déjà vus, la chaîne doit redonner à 1e-9 près le drawdown et le Sharpe publiés par E04 (Nasdaq-100) et E09 (4 marchés) pour les variantes 3, 4 et 7 à 10 pb. Sinon, arrêt avant les nouveaux marchés.
- **Anticipation** : les 3 signaux sont ceux de la chaîne auditée sur 604 dates simulées (`resultats/audit/audit_signaux.md`, colonnes 3, 4 et 7 propres). Pas de nouveau calcul de signal, donc pas de nouveau test de troncature. Un test vérifie que le chargement des nouveaux marchés refuse toujours le CAC 40.

## Variantes et nombre d'essais
Par nouveau marché : **ciblage de vol, JM D+1, JM × vol** = 3 variantes. Sur 3 marchés : **9 essais**, et le compteur passe de 90 à **99**. Le buy & hold sert de référence et n'est pas compté. Les stress de coûts ne sont pas comptés à part, comme dans E04 et E09. Les écarts sur les 5 marchés déjà vus n'ajoutent aucun essai : les 3 variantes y sont déjà comptées (E04, E09).

## Métriques
- **Principale (une seule)** : sur chaque nouveau marché, l'**écart de drawdown maximal JM × vol − ciblage de vol**, à 10 pb, avec IC à 95 % (bootstrap apparié par blocs de 250 jours, `ic_ecart_drawdown`). Un écart positif veut dire que le JM × vol perd moins.
- **Secondaires** :
  - l'écart de Sharpe JM × vol − vol, avec IC (blocs de 20, 60 et 120 jours) ;
  - les mêmes écarts à 20 et 30 pb ;
  - l'écart JM D+1 − vol (règle de H9, réplication sur 3 nouveaux marchés) ;
  - Sharpe, drawdown, Calmar, turnover et part investie de chaque variante et du buy & hold ;
  - les écarts JM × vol − vol, avec IC, sur les 5 marchés déjà vus (confirmatoire, sans effet sur le verdict).

## Critère de décision (fixé à l'avance)
Par nouveau marché, sur l'écart JM × vol − ciblage de vol à 10 pb (règle de H9) :
- **soutient H47** si l'IC de l'écart de drawdown est entièrement > 0 ;
- **la réfute** si l'IC de l'écart de drawdown contient zéro ou est entièrement < 0, **et** si l'IC de l'écart de Sharpe (blocs de 20 jours) contient zéro ou est entièrement < 0 ;
- **non concluant** sinon (drawdown non significatif, mais Sharpe significativement en faveur du JM × vol).

Sur les 3 nouveaux marchés :
- **H47 non réfutée si** au moins 2 marchés sur 3 la soutiennent ;
- **H47 réfutée si** au moins 2 marchés sur 3 la réfutent ;
- **Non concluant** sinon.

L'écart JM D+1 − vol (H9) et les 5 marchés déjà vus sont rapportés avec la même règle, à titre secondaire.

## Tests à écrire avant le lancement (données simulées uniquement)
- **Règle de décision** : cas limites (IC touchant zéro, Sharpe significatif positif avec drawdown non significatif, 1/1/1 sur 3 marchés).
- **Verrou** : le script refuse de tourner tant que le protocole porte la mention « en attente de la validation ».
- **Réserve** : `charger_marche("CAC")` lève toujours une erreur ; les codes HSI, TSX et SMI sont bien dans `MARCHES` de `experiences/marches.py`.
- **Extraction** : sur un marché simulé, le script ne garde que le buy & hold et les variantes 3, 4 et 7.

## Risques et biais connus
- **Faible puissance.** Avec des IC de drawdown de ±15 à 20 points (E09), un vrai gain de 5 points a peu de chances d'être significatif. Avec la règle de H9, « réfutée » veut dire **absence de preuve d'un gain**, pas preuve qu'il n'y en a pas. Ce sera écrit tel quel.
- **Un seul grand épisode.** Le drawdown maximal du test est souvent 2008 : l'écart principal repose sur un épisode par marché.
- **Paramètres hérités du Nasdaq-100** (pénalité 50, cible de vol = médiane d'entraînement) : c'est voulu (aucun ajustement sur les nouveaux marchés), mais le JM peut être mal réglé ailleurs.
- **Marchés choisis par moi** parmi ceux qu'offre Yahoo depuis 1990, avant de voir leurs résultats. Le Hang Seng a des trous plus nombreux (jours fériés locaux) ; le SMI a 10 mois d'entraînement de moins.
- **Indices de prix, pas ETF** : sans dividendes, sans frais de gestion, sans risque de change pour un investisseur en euros.
- **Le compteur passe à 99 essais.** Aucun Sharpe n'est revendiqué ; si un résultat devait l'être, il faudrait un DSR avec ce compteur.

## Résultat
*Lancé le 19/12/2026 après validation. Détail : [`e10_jm_vol.md`](../../resultats/experiences/e10_jm_vol.md).*

- Garde-fou passé sur les 5 marchés déjà vus.
- **Métrique principale** (JM × vol − vol, 10 pb) : Hang Seng +20,6 pt [−13,9 ; +49,8], TSX +10,0 pt [−7,9 ; +25,4], SMI +2,1 pt [−25,1 ; +29,5] ; IC de Sharpe contenant tous zéro. **H47 réfutée sur 3 marchés sur 3** (absence de preuve, faible puissance). La prédiction est confirmée.
- Secondaires : H9 (JM D+1 − vol) réfutée 3/3 sur les nouveaux marchés ; sur les 5 marchés déjà vus, aucun IC de JM × vol − vol n'exclut zéro. Verdicts identiques à 20 et 30 pb.
- Le ciblage de volatilité ne réduit presque pas le drawdown du Hang Seng (−59 % contre −60 %) : baisse lente de 2018 à 2024.
- 9 essais au journal, compteur 90 → 99. Conséquence écrite d'avance : le ciblage de volatilité seul reste la stratégie du Plan F.

## Écarts au protocole
- **Verrou corrigé après la validation, avant le lancement** : le script cherchait la phrase « en attente de la validation » dans tout le protocole, et la section « Tests » la cite. Il refusait donc de tourner même validé. Le code cherche désormais « Statut : en attente de la validation », c'est-à-dire la ligne de statut seule. Aucun effet sur la méthode ni sur les chiffres.
- Ajout après le lancement de **contrôles descriptifs** (dates des drawdowns, position du JM en 2008, signe des écarts sur 8 marchés). Aucune variante nouvelle, aucun essai compté, aucun effet sur le verdict.
