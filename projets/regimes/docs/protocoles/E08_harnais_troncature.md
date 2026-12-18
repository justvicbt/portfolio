# E08 — Harnais anti-anticipation par troncature

- **Piste** : P3 · **Statut** : brouillon — **lire d'abord les 3 papiers de 2026** ([`lectures.md`](../lectures.md), section « Fuite temporelle »)

## Question
Un test générique de troncature détecte-t-il de façon fiable les anticipations dans du vrai code de backtest, là où l'audit statique a échoué ?

## Conception (à confronter aux papiers de 2026)
```python
def verifier_troncature(calcul, donnees, n_dates=30, graine=0, tolerance=1e-9) -> Rapport:
    """`calcul(donnees_jusqua_T) -> Series de signaux indexée par date`.
    Pour n_dates dates T tirées au hasard (après une période de chauffe) :
    compare calcul(donnees[:T]).loc[T] à calcul(donnees).loc[T].
    Rapport : dates en écart, ampleur, première date fautive."""
```
- Cas à gérer : modèles réajustés (graine fixée), signaux catégoriels (numéros d'états : comparer après alignement, voir E02), coût de calcul (échantillonner les dates).
- Variante plus forte : **perturbation du futur**. On remplace les données après T par du bruit, et le signal en T ne doit pas bouger. Cela détecte aussi les fuites qui ne passent pas par la longueur de la série (par exemple, une normalisation globale).

## Validation de l'outil
| Cas | Attendu |
|---|---|
| E00 A (ajustement + Viterbi global) | Signalé |
| E00 B (Viterbi sur le test) | Signalé |
| E00 B' (lissage) | Signalé |
| E00 C (filtré / `predict_online`) | Passe |
| Normalisation sur tout l'échantillon | Signalé (par la perturbation du futur) |
| `shift(-1)` dans une variable | Signalé |
| `bfill` sur des trous | Signalé si un trou existe avant T |

## Application à de vrais dépôts
Brancher : akash-kumar5/CryptoMarket_Regime_Classifier, LSEG, jackson-video-resources, QuhiQuhihi, Marblez. Prédiction : signale akash et passe jackson et QuhiQuhihi. Pour LSEG, l'outil ne signale rien si on compare après alignement : l'inversion d'étiquettes n'est pas une anticipation, et doit être testée par E02.

## Critère de décision
- L'outil est retenu s'il classe correctement les 7 cas de validation sur 20 relances (graines différentes), sans faux positif.

## Résultat
*(à remplir)*
