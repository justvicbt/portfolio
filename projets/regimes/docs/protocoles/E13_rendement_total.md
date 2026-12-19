# E13 — Rendement total et cash rémunéré : une conclusion s'inverse-t-elle ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 19/12/2026. Origine : revue critique du 19/12/2026 (FAI-02, NP-14). Choix de Victor du 19/12/2026 : États-Unis seulement ; conclusions d'E04, E09, E10 et E12 ; H56 réfutée au moindre changement ; Nasdaq-100 avec cash seul ; dernier taux prolongé en fin de série. **Statut : validé par Victor le 19/12/2026, avant tout lancement sur les données de test** (protocole commité tel quel en `6896970`, seule cette ligne a changé).
- **Hypothèse testée** : **H56** ([registre](../hypotheses.md)) : *passer en rendement total avec un cash rémunéré n'inverse aucune conclusion.*
- **Piste** : NP-14 ([pistes](../pistes.md)).

## Question
Tous les backtests utilisent des indices de prix sans dividendes (sauf le DAX) et un cash à 0 %. Les deux biais vont en sens contraires : sans dividendes, le buy & hold (100 % investi) perd plus que les stratégies moins investies ; avec un cash à 0 %, toute sortie du marché est pénalisée. Les conclusions décisives tiennent-elles avec des rendements réalistes ?

## Hypothèse et prédiction
- **Prédiction : H56 non réfutée**, aucun des 18 contrôles ne change. Les taux ont été proches de 0 de 2009 à 2021, les stratégies sont investies à 82–91 % (ciblage) ou moins (JM), et les dividendes du S&P 500 (environ 2 % par an sur l'entraînement) jouent sur toutes les variantes à proportion de leur exposition.
- **Point fragile, connu d'avance** : l'écart de Sharpe ciblage − buy & hold sur le Nasdaq-100 a un IC publié de [−0,017 ; +0,300]. Le cash rémunéré profite au ciblage : un IC qui passe au-dessus de zéro est possible, et il réfuterait H56 selon la règle choisie.

## Données
- **Positions inchangées** : celles d'E04 (Nasdaq-100) et d'E09/E10 (S&P 500), calculées sur les indices de prix (`e09_replication.poids`).
- **Part investie** :
  - S&P 500 : **`^SP500TR`** (Yahoo, rendement total, depuis 1988). Contrôle sur l'entraînement 1988–2007 : corrélation avec l'indice de prix 0,9992, dividende implicite 2,26 % par an. Aucune date de test manquante.
  - Nasdaq-100 : **indice de prix** (aucune série en rendement total gratuite : `^NDXT` s'est révélé être un autre indice, le Nasdaq-100 Technology Sector). Seul le cash est corrigé.
- **Part en cash** : taux sans risque quotidien **RF** de Kenneth French (bons du Trésor US à 1 mois), **lu seulement à partir de 1985** (la période 1926–1984 est la réserve du test final E15, et le code n'en lit aucune ligne). La série s'arrête au 30/10/2026 : les **32 dernières séances** du S&P 500 prennent le dernier taux connu (causal).
- **Périodes de test** : celles d'E04 (Nasdaq-100, 2008-01-01 → 2024-09-27) et d'E09 (S&P 500, 2008-01-01 → 2026-12-16). **Données déjà vues** : test de robustesse, pas de découverte.
- **Interdit** : changer les contrôles ou la règle après avoir vu un résultat.

## Méthode
- Rendement net du jour : `position × rendement de l'actif + (1 − position) × RF − |Δposition| × 10 pb`.
- **Garde-fou** : avec le rendement de l'indice de prix et un cash à 0 %, la chaîne doit redonner à 1e-9 près le drawdown et le Sharpe publiés par E04 et E09 pour le buy & hold, le ciblage de vol, le JM D+1 et le JM × vol. Sinon, arrêt.
- **Comparaisons recalculées** (10 pb, mêmes bootstraps que E04 : drawdown par blocs de 250 jours, Sharpe par blocs de 20, 60 et 120 jours) :
  - JM D+1 − ciblage de vol (H9) ;
  - JM × vol − ciblage de vol (H47) ;
  - ciblage de vol − buy & hold ;
  - rang du ciblage face à 1 000 placebos sur la CDaR à 95 % (E12, même méthode, même graine).
- Le Sharpe garde la définition du projet (rendements bruts, pas en excès du taux sans risque), pour rester comparable aux résultats publiés.

## Variantes et nombre d'essais
Par marché : ciblage de vol, JM D+1, JM × vol et la famille de placebos, réévalués avec les nouveaux rendements = 4 variantes. Sur 2 marchés : **8 essais**, le compteur passe de 115 à **123**. Le buy & hold sert de référence et n'est pas compté.

## Métriques
- **Principale (une seule)** : le **nombre de contrôles qui changent** par rapport aux résultats publiés, parmi 18 (9 par marché) :
  - pour chacune des 3 comparaisons, le statut de l'IC de drawdown et celui de l'IC de Sharpe (20 jours) : « > 0 », « < 0 » ou « contient 0 » (6 contrôles) ;
  - le verdict de H9 et celui de H47 selon la règle d'E04 (2 contrôles) ;
  - « le ciblage soutient H48 » (au moins 95 % des placebos battus, 1 contrôle).
- **Secondaires** : les écarts eux-mêmes et leurs IC (avant et après), Sharpe et drawdown de chaque variante, nombre de séances au cash prolongé.

## Puissance
Sans objet au sens habituel : E13 ne cherche pas à détecter un effet, il vérifie que des statuts publiés ne basculent pas. Les contrôles les plus proches d'une bascule sont connus d'avance (voir la prédiction). Les MDE a posteriori des comparaisons sont dans [`mde_a_posteriori.md`](../../resultats/experiences/mde_a_posteriori.md).

## Critère de décision (fixé à l'avance)
- **H56 réfutée si** au moins un des 18 contrôles change (un verdict, un statut d'IC, ou « soutient H48 »).
- **H56 non réfutée sinon.**
- Une réfutation n'invalide pas automatiquement l'ancienne conclusion : elle oblige à la réécrire avec les rendements réalistes, dans le README et le registre.

## Tests écrits avant le lancement (sans données de test)
- RF : aucune ligne antérieure à 1985 n'est lue, même illisible.
- Rendement avec cash : formule à la main ; avec un cash à 0 %, identique à E03.
- Cash aligné : prolongation causale et comptage des séances prolongées.
- Statuts d'IC, détection des changements (dont le verdict H9 qui bascule avec l'IC), verdict de H56 ; verrou de validation.

## Risques et biais connus
- **Nasdaq-100 sans dividendes** : seule la correction du cash s'applique. Son rendement de dividende est faible, mais non mesuré ici.
- **Un seul pays** : les 6 autres marchés (indices de prix, sauf le DAX) restent sans correction, faute de données gratuites. Limite écrite.
- **Cash au taux US à 1 mois** : pas de frais de gestion, pas de fiscalité.
- **Prolongation du dernier taux** sur 32 séances (novembre–décembre 2026).
- **Le compteur passe à 123 essais.**

## Résultat
*Lancé le 19/12/2026 après validation (10 s). Détail : [`e13_rendement_total.md`](../../resultats/experiences/e13_rendement_total.md).*

- Garde-fou passé sur les 2 marchés.
- **H56 non réfutée : 0 changement sur 18 contrôles.** La prédiction est confirmée.
- Point fragile : la borne basse de l'IC de Sharpe ciblage − buy & hold sur le Nasdaq-100 passe de −0,017 à −0,010, sans franchir zéro.
- S&P 500 en rendement total : Sharpe du ciblage 0,76 contre 0,61 pour le buy & hold ; drawdown maximal −23,5 % contre −51,8 %.
- 8 essais au journal, compteur 115 → 123.

## Écarts au protocole
- Aucun.
