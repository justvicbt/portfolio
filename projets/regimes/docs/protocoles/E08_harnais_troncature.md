# E08 — Harnais anti-anticipation par troncature et perturbation du futur

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience. Après le lancement, on n'y change plus que les sections « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 18/12/2026 (brouillon de la session 2 complété après la lecture de Zhang et al. 2026 et de Fonseca 2026). Choix validés par Victor le 18/12/2026 : fonctions des dépôts recopiées (aucun code extérieur exécuté) ; critère strict 0 manquée / 0 fausse alerte ; 0 essai au journal. **Statut : en attente de la validation finale et du commit par Victor.**
- **Hypothèse** : **H46** (nouvelle, ajoutée au registre le 18/12/2026) : *un harnais dynamique durci (toutes les dates, perturbations multiples du futur) détecte toutes les fuites d'un corpus contrôlé, sans fausse alerte, alors que la version minimale en rate.*
- **Piste** : P3 ; réservoir R31 ; Plan D (décision D1 du 18/12/2026)

## Question
Un outil générique qui **exécute** le calcul (au lieu de lire le code) détecte-t-il de façon fiable les anticipations dans du code de signaux et de régimes, là où l'audit par expressions régulières a échoué (`audit_verifie.md`) ? Et combien de fuites la version naïve de ce même outil rate-t-elle (Fonseca 2026) ?

## Hypothèse et prédiction
- La **version minimale** (celle du brouillon : troncature seule, 30 dates tirées au hasard) rate au moins les cas construits pour l'échapper (M1 et M2 ci-dessous).
- La **version durcie** les détecte tous, sans fausse alerte sur les cas propres.
- Ce que l'outil **ne peut pas** faire, et qui sera écrit dans sa documentation : prouver l'absence d'anticipation. Son silence ne certifie rien (Fonseca 2026, théorème 3).

## L'outil (conception fixée ici)
```python
def verifier_anticipation(calcul, donnees, *, dates=None, max_dates=500, perturbations=PERTURBATIONS,
                          graine=0, tolerance=1e-9) -> Rapport:
    """calcul(donnees_jusqua_T ou donnees_perturbees) -> Series de signaux indexée par date.
    Pour chaque date T testée :
      1. troncature : calcul(donnees[:T]).loc[T] == calcul(donnees).loc[T] ;
      2. perturbation du futur : pour chaque perturbation p, calcul(p(donnees, T)).loc[T] == calcul(donnees).loc[T],
         où p remplace toutes les lignes APRÈS T et laisse ≤ T intact.
    Rapport : verdict (fuite vue / aucune fuite vue), dates fautives, première date fautive, ampleur, mode."""
```
- **Dates** : toutes les dates après la période de chauffe si leur nombre est ≤ `max_dates`, sinon `max_dates` dates **régulièrement espacées** (pas tirées au hasard). Réponse à M1.
- **Perturbations du futur** (fixées ici) : (a) rendements futurs remplacés par un rééchantillonnage des rendements passés ; (b) les mêmes, avec le signe inversé ; (c) les mêmes, multipliés par 5 ; (d) prix futurs remplacés par une constante. Elles sont appliquées aux colonnes de rendement ou de prix, et les prix sont reconstruits de façon cohérente. Plusieurs amplitudes et signes répondent à M2 (une perturbation qui ne fait pas franchir un seuil ne voit rien).
- **Comparaison** : égalité à `tolerance` près pour les nombres, égalité stricte pour les catégories. Les numéros d'états ne sont pas réalignés (c'est la question d'E02). Le corpus utilise donc des signaux « haussier / baissier » déjà étiquetés.
- **Version minimale** (comparaison) : troncature seule, 30 dates tirées au hasard, aucune perturbation. C'est la conception du brouillon de la session 2.

## Corpus de validation (vérité fixée par construction)
Données : marché **simulé** à deux régimes (comme `tests/`), plus le **Nasdaq-100 d'E00** pour les cas E00. On ne calcule **aucune performance** : seuls les signaux sont comparés.

| # | Cas | Attendu | Mécanisme |
|---|---|---|---|
| 1 | E00 A : HMM ajusté et décodé (Viterbi) sur toute la série | Fuite | Décodage d'un bloc + ajustement global |
| 2 | E00 B : HMM ajusté sur l'entraînement, Viterbi sur le test | Fuite | Décodage d'un bloc |
| 3 | E00 B' : lissage avant-arrière | Fuite | Décodage d'un bloc |
| 4 | JM `predict()` sur le test | Fuite | Décodage d'un bloc |
| 5 | Normalisation (moyenne, écart-type) sur toute la série | Fuite | Statistique globale |
| 6 | Variable décalée `shift(-1)` | Fuite | Réétiquetage d'une donnée future (M3) |
| 7 | `bfill` sur des trous | Fuite | Remplissage par le futur |
| 8 | Moyenne mobile centrée (3 jours de futur, comme TEMP_CENTER de Zhang) | Fuite | Fenêtre non causale |
| 9 | **M1** : fuite à quelques dates seulement (le dernier jour de chaque trimestre, le signal lit le rendement du lendemain) | Fuite | Échappe à un échantillon de dates |
| 10 | **M2** : seuil sur le futur (signal = 1 si le rendement des 5 jours suivants dépasse +15 %, événement rare) | Fuite | Échappe à une perturbation faible |
| 11 | E00 C : filtre avant du HMM | Propre | — |
| 12 | JM `predict_online` | Propre | — |
| 13 | Règle 200 jours et ciblage de volatilité d'E04 | Propre | — |
| 14 | Variables d'E00 (moyennes exponentielles) | Propre | — |
| 15 | Normalisation sur une fenêtre qui s'agrandit (expanding) | Propre | — |

Chaque cas est lancé avec **20 graines** différentes, qui changent les dates tirées de la version minimale, les rééchantillonnages et le marché simulé.

## Application à de vrais dépôts
Les deux failles confirmées par l'audit : akash-kumar5/CryptoMarket_Regime_Classifier (étiquettes HMM décodées sur tout l'historique) et LSEG (numéros d'états non réalignés). Plus deux dépôts jugés propres : QuhiQuhihi/regime_model et jackson-video-resources. **On n'exécute pas le code de ces dépôts.** On recopie dans `tests/` la seule fonction de calcul du signal (quelques lignes), avec sa référence fichier:ligne, le commit et la licence, puis on la passe à l'outil.
Prédiction : akash signalé ; QuhiQuhihi et jackson non signalés ; LSEG non signalé (l'inversion d'étiquettes n'est pas une anticipation, c'est E02).

## Variantes et nombre d'essais
**0 essai ajouté au journal** : E08 n'évalue aucune stratégie et ne calcule aucune performance sur des données de test. Les signaux du Nasdaq-100 sont recalculés, pas backtestés. Une ligne « 0 variante » est quand même ajoutée au journal.

## Métriques
- **Principale (une seule)** : **nombre de fuites manquées par la version durcie** (faux négatifs) sur les 10 cas avec fuite × 20 graines = 200 essais.
- Secondaires : faux positifs de la version durcie (5 cas propres × 20 graines = 100 essais) ; faux négatifs et faux positifs de la version minimale ; temps de calcul par cas ; verdicts sur les dépôts réels.

## Critère de décision (fixé à l'avance)
- **H46 non réfutée** si la version durcie a **0 faux négatif sur 200** et **0 faux positif sur 100**, **et** que la version minimale rate au moins un cas parmi M1 et M2.
- **H46 réfutée** si la version durcie rate au moins une fuite (on documente laquelle, et pourquoi).
- **Non concluant** si la version durcie est parfaite mais que la version minimale l'est aussi : le durcissement n'aurait alors rien apporté sur ce corpus.
- Quelle que soit l'issue, la documentation de l'outil dira qu'un silence ne prouve rien.

## Tests à écrire avant le lancement
- Les perturbations laissent les données ≤ T **strictement** identiques et changent bien les données > T.
- Le harnais signale `lambda d: d.shift(-1)` et laisse passer `lambda d: d.shift(1)` sur une série simple (test du test).
- Les dates choisies sont déterministes pour une graine donnée.

## Risques et biais connus
- **Corpus construit par moi** : les cas M1 et M2 sont faits pour échapper à la version minimale, donc les taux de manque sont des preuves d'existence, pas des fréquences réelles (même réserve que Fonseca 2026).
- **Coût de calcul** : les cas qui réajustent un modèle à chaque troncature (cas 1) sont lents. Si nécessaire, `max_dates` est réduit **pour ce seul cas**, ce qui sera noté dans les écarts.
- Concurrence 2026 (Zhang et al., Fonseca) : la contribution n'est pas l'idée, mais un outil simple, testé et appliqué au cas des **détecteurs de régime**, que ces travaux ne couvrent pas.

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*
