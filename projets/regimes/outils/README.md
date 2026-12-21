# Outil anti-anticipation

*Vérifier, en l'exécutant, qu'un calcul de signaux ou de régimes n'utilise pas de données futures.*

Un fichier, [`anticipation.py`](anticipation.py), qui ne dépend que de numpy et de pandas. On peut le copier tel quel dans un autre projet.

## Le principe

Un signal connu à la date T ne doit dépendre que des données jusqu'à T. L'outil prend votre fonction de calcul et, pour chaque date T testée, vérifie que la valeur en T ne bouge pas quand on change le futur :

1. **Troncature** : on recalcule avec les seules données jusqu'à T ;
2. **Perturbations du futur** : on remplace tout ce qui suit T, de 4 façons :
   - rendements rééchantillonnés dans le passé ;
   - les mêmes, avec le signe inversé ;
   - les mêmes, multipliés par 5 ;
   - prix constant.

Si la valeur en T change dans l'un de ces cas, le calcul lit le futur.

Pourquoi tout cela ? Un test sur quelques dates rate les fuites qui ne se manifestent qu'à certains moments. Le décodage de Viterbi d'un détecteur de régime en est un exemple : l'état ne change qu'autour des bascules. De même, une troncature seule rate une fuite qui ne se déclenche qu'au-delà d'un seuil. C'est pourquoi l'outil teste par défaut **toutes** les dates (500 au plus, régulièrement espacées) et ajoute les perturbations.

## Utilisation

```python
import numpy as np
import pandas as pd
from outils.anticipation import verifier_anticipation

# Données : un DataFrame indexé par date, avec une colonne `ret` (rendements) et une colonne `close` (prix).
rng = np.random.default_rng(0)
ret = pd.Series(rng.normal(0.0003, 0.01, 1000), index=pd.bdate_range("2015-01-01", periods=1000))
donnees = pd.DataFrame({"ret": ret, "close": 100 * (1 + ret).cumprod()})

def signal_propre(d):
    """Au-dessus de la moyenne mobile 200 jours : 1, sinon 0."""
    return (d["close"] > d["close"].rolling(200).mean()).astype(float)

def signal_fautif(d):
    """Même règle, mais avec une volatilité normalisée sur TOUTE la série : anticipation."""
    vol = d["ret"].rolling(20).std()
    return signal_propre(d) * (vol < vol.median()).astype(float)

print(verifier_anticipation(signal_propre, donnees))
# Aucune fuite vue sur 500 dates (ce n'est PAS une preuve d'absence d'anticipation).
print(verifier_anticipation(signal_fautif, donnees))
# FUITE : … date(s) fautive(s) sur 500, première le …, modes […], écart max 1.
```

**Ce que doit faire `calcul`** : recevoir le DataFrame (éventuellement tronqué ou perturbé) et renvoyer une `Series` ou un `DataFrame` indexé par date, avec une valeur par date. Si vous renvoyez un DataFrame, le rapport nomme les colonnes qui fuient (`rapport.colonnes_fautives`).

**Ce que contient le rapport** (`Rapport`) :
- `fuite` ;
- `dates_testees` ;
- `dates_fautives` et `premiere_date_fautive` ;
- `modes` : les tests qui ont vu la fuite (troncature, ou le nom de la perturbation) ;
- `ecart_max` ;
- `colonnes_fautives` ;
- `erreurs` : les essais où le calcul a planté sur des données perturbées. Ces essais n'ont rien testé.

**Paramètres utiles** :

| Paramètre | Défaut | Rôle |
|---|---|---|
| `dates` | toutes après `chauffe` | Dates candidates (par exemple, seulement la période de test) |
| `chauffe` | 10 % de la série | Lignes ignorées au début (fenêtres pas encore remplies) |
| `max_dates` | 500 | Au-delà, dates régulièrement espacées. Baissez-le seulement si le calcul est lent, car vous réduisez alors ce que le test peut voir |
| `perturbations` | les 4 | `()` donne la troncature seule |
| `tolerance` | 1e-9 | Écart toléré (deux NaN au même endroit sont égaux) |
| `arret_premiere_fuite` | False | Arrêter dès la première fuite (rapide pour un simple oui/non) |

`verifier_minimal` est la version naïve : troncature seule, sur 30 dates tirées au hasard. Elle ne sert qu'à comparer.

## Pour un détecteur de régime

- **Mettez dans `calcul` tout ce qui peut fuir.** Si le modèle est ajusté en dehors de `calcul`, l'outil teste le signal *à modèle donné*, mais pas une fuite par l'ajustement (par exemple un HMM ajusté sur toute la série). Pour tester l'ajustement, ajustez dans `calcul`, sur la période d'entraînement.
- **Testez le signal, pas seulement le rendement.** Sur le rendement d'une stratégie décalée de deux jours, le décodage d'un bloc n'a été vu qu'à 1 date sur 40 dans nos essais. Sur le signal, il a été vu à 5 dates sur 30.
- **Une boucle de backtest qui associe le signal de t au rendement de t+1 s'arrête la veille de la fin.** L'outil y verrait une fausse alerte (date T absente du calcul tronqué). Il faut en extraire le calcul du signal.

## Ce que l'outil ne fait pas

- **Il ne prouve pas l'absence d'anticipation.** Il n'essaie que certaines dates et certaines perturbations (Fonseca 2026, arXiv 2607.04958). Un rapport « aucune fuite vue » veut dire : pas de fuite trouvée par ces tests.
- **Seules les colonnes `ret` et `close` sont perturbées.** Une fuite qui passe par une autre colonne (volume, autre actif) n'est vue que par la troncature.
- **Il ne réaligne pas les numéros d'états.** Un modèle réajusté qui permute ses étiquettes n'anticipe pas, mais il peut changer de position sans raison. C'est un autre problème, que l'outil ne voit pas.
- **Il recalcule tout, pour chaque date et chaque test.** Comptez (1 + 4) × nombre de dates appels de `calcul`.

## Validation

- **Corpus de fuites connues** ([E08](../resultats/experiences/e08_harnais.md), protocole préenregistré), 15 cas × 20 graines :
  - 200 fuites sur 200 trouvées, 0 fausse alerte sur 100 cas propres ;
  - la version naïve rate 64 fuites, dont le Viterbi 16 fois sur 20.
  - Le corpus a été construit par l'auteur de l'outil : ces chiffres prouvent que ces fuites existent et qu'il les voit, pas qu'il verrait toutes celles du code réel.
- **4 dépôts GitHub de détecteurs de régime** : les 4 jugés comme prévu, dont 1 fuite confirmée (étiquettes HMM décodées sur tout l'historique).
- **La chaîne complète de ce projet** ([audit](../resultats/audit/audit_signaux.md)), 604 dates simulées : seules les 2 variantes qui fuient par construction sont signalées.
- Tests : [`tests/test_outil_anticipation.py`](../tests/test_outil_anticipation.py). Ils vérifient notamment qu'un `shift(-1)` est signalé et qu'un `shift(1)` passe.

## Plusieurs marchés, plusieurs fuseaux : `verifier_horodate`

Avec plusieurs marchés rangés par date, la clôture de New York du jour T est sur la même ligne qu'une décision prise à Tokyo ce jour-là, environ 15 heures plus tôt. `verifier_anticipation` ne la voit pas (cas M3, protocole E24). `verifier_horodate` raisonne en instants de clôture :

```python
from outils.anticipation import verifier_horodate
fermetures = {"ret_jp": ("Asia/Tokyo", "15:00"), "ret_us": ("America/New_York", "16:00")}
rapport = verifier_horodate(calcul, donnees, fermetures, decision=("Asia/Tokyo", "15:00"))
```

Une cellule est future si son marché clôture après la clôture du marché de décision le jour T (UTC, heure d'été comprise ; une clôture au même instant est supposée connue). Avec une seule horloge, l'outil revient à la version par dates.

## Gravité d'une fuite : `gravite_par_metrique`

Une fuite ne touche pas toutes les métriques. `gravite_par_metrique(calcul, donnees, dates, metriques)` reconstruit la version en temps réel du signal (en chaque date, le calcul fait avec les seules données jusque-là), puis compare les métriques de la stratégie « position × rendement du lendemain » avec le signal complet et avec sa version en temps réel, sur les mêmes jours. Exemple (protocole E38) : la constante d'échelle de Moreira-Muir, calée sur tout l'échantillon, ne change presque pas le Sharpe mais change le drawdown et l'alpha.

