# E08 — Un harnais qui exécute le calcul détecte-t-il les anticipations ?

Outil : [`outils/anticipation.py`](../../outils/anticipation.py) · Code de l'expérience : [`experiences/e08_harnais.py`](../../experiences/e08_harnais.py) · Tests : [`tests/test_outil_anticipation.py`](../../tests/test_outil_anticipation.py) · Données brutes : [`e08_corpus.csv`](e08_corpus.csv), [`e08_depots.csv`](e08_depots.csv), [`e08_m2_seuil_15.csv`](e08_m2_seuil_15.csv) · Protocole préenregistré : [`E08_harnais_troncature.md`](../../docs/protocoles/E08_harnais_troncature.md) (commit `2f593fd`)

## Question

L'audit des dépôts par expressions régulières a échoué. Un outil qui **exécute** le calcul détecte-t-il de façon fiable les anticipations dans du code de signaux et de régimes ? Et une version naïve du même outil (troncature seule, 30 dates au hasard) en rate-t-elle, comme le prédit Fonseca 2026 ?

## Protocole

- **Version durcie** : toutes les dates après la chauffe (500 au plus, régulièrement espacées), avec la troncature et 4 perturbations du futur (rééchantillonnage, signe inversé, amplitude ×5, prix constant).
- **Version minimale** : troncature seule, sur 30 dates tirées au hasard.
- **Corpus** : 15 cas dont la vérité est connue par construction. 10 ont une fuite, dont M1 (fuite à quelques dates seulement) et M2 (seuil rare sur le futur). 5 sont propres. Chaque cas est lancé avec 20 graines. Les cas 1 à 4, 11 et 12 tournent sur le Nasdaq-100 d'E00, les autres sur un marché simulé.
- **Aucune performance calculée** : seuls les signaux sont comparés. Il y a donc 0 essai au journal.
- **Règle de décision** : H46 est non réfutée si la version durcie a 0 fuite manquée sur 200 et 0 fausse alerte sur 100, **et** si la version minimale rate M1 ou M2.

## Résultats

| # | Cas | Fuite ? | Durcie : fuite vue | Minimale : fuite vue |
|---|---|---|---|---|
| 1 | E00 A : HMM ajusté et décodé sur toute la série | oui | 20/20 | 12/20 |
| 2 | E00 B : Viterbi sur le test | oui | 20/20 | **4/20** |
| 3 | E00 B' : lissage avant-arrière | oui | 20/20 | 20/20 |
| 4 | JM `predict()` sur le test | oui | 20/20 | 13/20 |
| 5 | Normalisation sur toute la série | oui | 20/20 | 20/20 |
| 6 | `shift(-1)` | oui | 20/20 | 20/20 |
| 7 | `bfill` sur des trous | oui | 20/20 | 20/20 |
| 8 | Moyenne mobile centrée | oui | 20/20 | 20/20 |
| 9 | **M1** : fuite au dernier jour ouvré du trimestre | oui | 20/20 | **7/20** |
| 10 | **M2** : seuil rare sur le futur (+25 %, voir les écarts) | oui | 20/20 | **0/20** |
| 11 | E00 C : filtre avant du HMM | non | 0/20 | 0/20 |
| 12 | JM `predict_online` | non | 0/20 | 0/20 |
| 13 | Règle 200 jours et ciblage de volatilité (E04) | non | 0/20 | 0/20 |
| 14 | Variables d'E00 | non | 0/20 | 0/20 |
| 15 | Normalisation sur une fenêtre qui s'agrandit | non | 0/20 | 0/20 |

- **Version durcie** : **0 fuite manquée sur 200, 0 fausse alerte sur 100.** Par la règle de trois, le taux de manque sur *ce corpus* est inférieur à 1,5 % avec 95 % de confiance, et le taux de fausses alertes inférieur à 3 %.
- **Version minimale** : 64 fuites manquées sur 200 : M1 13 fois, M2 20 fois, et aussi E00 B 16 fois, E00 A 8 fois, JM `predict()` 7 fois. Elle n'a aucune fausse alerte.
- **M2 au seuil du protocole (+15 %)** : la version durcie détecte la fuite 20 fois sur 20, la version minimale 1 fois sur 20. Le verdict est le même.

**H46 : NON RÉFUTÉE.** La prédiction est confirmée.

### Ce qui fait la différence

- **Pour 9 cas sur 10, c'est le nombre de dates, pas les perturbations.** La première fuite vue par la version durcie l'est par la troncature dans les cas 1 à 9. Le décodage de Viterbi (E00 B) ne change l'état qu'autour des changements de régime : sur la plupart des dates, la troncature donne le même état, et 30 dates au hasard tombent rarement au bon endroit. C'est le mécanisme M1 de Fonseca, produit ici **sans l'avoir construit** : les détecteurs de régime y sont naturellement exposés.
- **Pour M2, ce sont les perturbations.** La troncature ne voit rien (le seuil n'est jamais franchi dans les données réelles). Seule l'amplitude ×5 le fait franchir.

### Dépôts réels (graine 0, marché simulé)

| Dépôt | Prédiction | Verdict de l'outil | Remarque |
|---|---|---|---|
| akash-kumar5 (étiquettes HMM sur tout l'historique) | fuite | **fuite** (309 dates fautives sur 450, tous les modes) | Confirme l'audit manuel |
| LSEG (numéros d'états bruts) | pas de fuite | aucune fuite vue (30 dates) | L'inversion d'étiquettes est un autre problème (E02), invisible ici |
| QuhiQuhihi (filtre avant mensuel) | pas de fuite | aucune fuite vue (30 dates) | 13 essais `prix_constant` en erreur (variance nulle sur la fenêtre) : non testés |
| jackson (MIT) | pas de fuite | aucune fuite vue (450 dates) | 21 troncatures en erreur pendant la chauffe (série tronquée plus courte que les 252 jours d'apprentissage, sans signal en T de toute façon) |

Les 4 prédictions sont justes. Pour les 3 dépôts silencieux, ce silence **ne prouve pas** qu'ils sont propres.

### Temps de calcul (moyenne par graine, version durcie)

Les cas qui réajustent un modèle à chaque appel sont lents : 90 s pour le filtre HMM (50 dates) et 36 s pour le JM en ligne (500 dates). Les cas vectorisés prennent moins de 2 s. Le corpus a duré 56 minutes au total, et les dépôts avec la vérification de M2 1 min 30.

## Revue (liste de `/revue-backtest`, adaptée : il n'y a pas de backtest)

1. **Anticipation** : l'outil a un test du test (`shift(-1)` signalé, `shift(1)` accepté). Les perturbations ne touchent pas les données ≤ T (test sur les 4 modes). Ce point passe.
2. **Coûts** : ne s'applique pas, aucune performance n'est calculée.
3. **Essais multiples** : 0 essai sur des données de test. Le protocole a été préenregistré et commité avant le lancement.
4. **Statistiques** : ce sont des comptages, pas des Sharpe. Les bornes de la règle de trois sont données plus haut.
5. **Référence** : la version minimale sert de référence. Elle est battue sur 5 cas avec fuite.
6. **Placebo** : ne s'applique pas. Les 5 cas propres jouent le rôle de contrôle négatif.
7. **Robustesse** : 20 graines, deux jeux de données (simulé et Nasdaq-100), M2 à deux seuils. **Limite** : un seul marché simulé.
8. **Concentration** : ne s'applique pas.
9. **Réalisme** : **c'est la vraie limite.** Le corpus a été construit par moi, en connaissant l'outil. Les taux sont des preuves d'existence, pas des fréquences dans le code réel (même réserve que Fonseca 2026).

**Conclusion : tient sous réserve** d'un corpus construit par l'auteur de l'outil, de l'écart de seuil pour M2 (sans effet sur le verdict) et du périmètre de l'outil décrit ci-dessous.

## Limites de l'outil (écrites aussi dans sa documentation)

- **Un silence ne prouve rien.** L'outil n'essaie que certaines dates et certaines perturbations.
- **Seules les colonnes `ret` et `close` sont perturbées.** Une fuite qui passe par une autre colonne (volume, seconde série) n'est vue que par la troncature.
- **Il s'applique à une fonction de signal**, qui renvoie une valeur pour chaque date. Une boucle de backtest qui associe le signal au rendement du lendemain s'arrête la veille de la fin et déclenche une fausse alerte. Il faut en extraire le calcul du signal.
- **Un calcul qui plante sur des données perturbées est noté « en erreur »**, ni fuite ni preuve. Ce cas a été découvert pendant l'expérience (voir les écarts).
- **Les numéros d'états ne sont pas réalignés.** Un modèle réajusté peut permuter ses étiquettes sans aucune anticipation (LSEG) : c'est la question d'E02.
- **Les cas E00 2 à 4, 11 et 12 ajustent le modèle une seule fois sur l'entraînement.** L'outil teste le signal à modèle donné, pas la fuite par l'ajustement, sauf dans le cas 1, qui réajuste.
- **Le coût** : un recalcul complet par date et par mode. Pour un modèle lent, il faut réduire le nombre de dates, et M1 redevient alors possible.
