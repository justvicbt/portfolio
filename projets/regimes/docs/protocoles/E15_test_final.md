# E15 — Test final, lu une seule fois

*Écrit le 23/12/2026. Ce fichier porte le verrou du code et la correspondance entre les règles et le code. **Le texte de référence est le [préenregistrement OSF](../osf_brouillon.md)** ; en cas d'écart, c'est lui qui compte.*

- **Statut : en attente de la validation de Victor.**
- **Dépôt OSF : aucun pour l'instant.**

## Verrou (`experiences/e15_test_final.py`)
Le code refuse d'ouvrir une réserve tant que les quatre conditions ne sont pas réunies :
1. la première ligne ci-dessus devient exactement « **Statut : validé par Victor le JJ/MM/AAAA.** » ;
2. la seconde devient exactement « **Dépôt OSF : https://osf.io/xxxxx, le JJ/MM/AAAA.** » ;
3. le code et ce protocole sont commités ;
4. aucune lecture n'a déjà eu lieu : le fichier `e15_lecture.txt` est écrit juste avant la lecture, avec la date et le commit.

**Avant la lecture**, le code redonne l'effet moyen d'E48 (1e-9) et contrôle les trois empreintes. Un échec ici ne consomme pas la lecture. **Après**, il contrôle la structure gelée et l'unité des rendements, sans afficher de valeur. Tout arrêt après la lecture demande un avenant écrit.

## Ce que le code calcule
| Règle | Code |
|---|---|
| Fenêtres 1885–1925 et 1926–1984 datées séparément, épisodes réunis | `episodes`, `mesures` |
| Nuls GARCH et GJR ajustés sur chaque fenêtre (D19), dates réelles, 5 000 histoires ; paramètres 1990–2007 en secondaire | `ajuster`, `nuls` |
| Quatre verdicts de H86 ; intervalle percentile ×1 (P38) | `regle`, `verdict` |
| Écart avec l'exposition moyenne, trois tranches de perte, avec leurs nuls (D18) | `mesures` |
| Robustesse : frais × 2 et × 3, chaque fenêtre, sans la fermeture de 1914, sans 1929–1932 | `mesures` |
| H84 : corrélation contre les 95es centiles des deux nuls ; Fisher ×1 | `verdict_h84` |
| H49, descriptive : écart de CDaR par fenêtre, intervalle recalibré ; aucun verdict | `h49` |
| CAC 40, 2008–2026, en secondaire ; pas d'intervalle sous 3 épisodes | `analyser` |

## Choix faits en écrivant le code (à confirmer)
1. **CAC 40** : σ* = sa propre médiane 1990–2007, comme les quinze indices déjà étudiés. D19 garde le σ* du S&P 500 pour les fenêtres américaines. Ses nuls secondaires viennent de ses rendements de 1990–2007.
2. **1929–1932** : épisodes dont le creux tombe entre octobre 1929 et décembre 1932. La datation peut en trouver plusieurs.
3. **Fermeture de 1914** : épisode dont le pic est au plus tard fin juillet 1914 et le creux après la réouverture. Les mois sans cotation sont absents de la datation : aucun prix n'est inventé.
4. **Les filtres de robustesse s'appliquent aussi aux histoires simulées**, aux mêmes dates.
5. **Rendement de Schwert** : le premier champ, dividendes compris, pour rester comparable à celui de French.
6. **10 000 tirages** pour l'intervalle de H86, contre 400 pendant la calibration.

## Répétition sur de fausses réserves (`python -m experiences.e15_test_final repetition`)
*23/12/2026, 12 minutes ; sortie `e15_repetition.csv`. 40 fausses réserves par monde, aux longueurs réelles, tirées du GJR 1990–2007 ; 300 histoires par nul ; même code d'analyse que le lancement.*

| Monde fabriqué | Effet moyen | Verdicts |
|---|---|---|
| Aucun effet ajouté | −0,02 | 38 « non soutenue », **2 « soutenue »** (5 % de fausses alertes) |
| Le timing coûte | −0,09 | 40 « soutenue » |
| Le timing aide | +0,07 | 40 « contredite » |

- **Le code rend les verdicts attendus.** « En partie soutenue » n'est pas sorti ici ; ce cas est couvert par un test.
- **40 sur 40 n'est pas une puissance** : l'effet fabriqué est régulier, donc plus facile à voir qu'un effet réel. La puissance est celle d'[E45c](E45c_simulateur_final.md) (86 % à −0,10, 26 % à −0,05).

## Tests (`tests/test_e15_test_final.py`, 9)
Chaque condition du verrou ; formats des fichiers, sans convertir un jour hors réserve ; structure et unité ; fermeture de 1914 (positions de la réouverture et du lendemain fixées avant) ; frais à la main ; filtres et tranches ; quatre verdicts ; un coût et un gain fabriqués, bien retrouvés ; **répétition générale** avec de vrais fichiers au contenu inventé, une seule lecture, puis refus. Les chemins des vraies réserves sont remplacés avant chaque test.

## Résultat
*(rempli après la lecture unique)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*
