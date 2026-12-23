# E15 — Test final, lu une seule fois

*Écrit le 23/12/2026. Ce fichier porte le verrou du code et la correspondance entre les règles et le code. **Le texte de référence est le [préenregistrement OSF](../osf_brouillon.md)** ; en cas d'écart, c'est lui qui compte. **Après le dépôt, seul le texte déposé sur l'OSF fait foi.***

- **Statut : en attente de la validation de Victor.**
- **Code : commit `63b5017`.**
- **Dépôt OSF : aucun pour l'instant.**

## Gel du code (24/12/2026)
Code relu et validé par la revue n°5 au commit `63b5017`. **Plus aucun changement** dans `experiences/`, `outils/`, `veille/` ni dans les fichiers `e45c_*choix.csv` avant la fin du test final : le verrou refuserait le lancement. Si un changement devient indispensable : arrêt, nouvelle relecture, nouveau commit cité ici et sur OSF. E43 attend donc la fin du test final.

## Verrou (`experiences/e15_test_final.py`)
Le code refuse d'ouvrir une réserve tant que ces conditions ne sont pas réunies :
1. **les trois lignes ci-dessus** deviennent exactement « **Statut : validé par Victor le JJ/MM/AAAA.** », « **Code : commit `xxxxxxx`.** » et « **Dépôt OSF : https://osf.io/xxxxx, le JJ/MM/AAAA, commit `xxxxxxx`.** » ;
   - **L'adresse OSF s'écrit `https://osf.io/xxxxx`, sans barre oblique finale**, en minuscules et chiffres. Avec une barre finale, le verrou refuse la ligne ;
2. **le commit cité est le même** dans E15 et sur OSF, et le code lancé lui est identique : `experiences/`, `outils/`, `veille/` et les fichiers `e45c_*choix.csv` ;
3. ces fichiers et ce protocole sont commités ;
4. **aucune lecture n'a déjà eu lieu.**

**Avant la lecture**, dans l'ordre : E48 est reproduite (1e-9), les trois empreintes sont contrôlées, puis le **format des trois fichiers sur le texte brut**, sans conversion ni affichage. Un échec ici ne consomme pas la lecture.
**Après la lecture** : structure gelée et unité des rendements, sans afficher de valeur.

## Une seule lecture, et la reprise après une panne
- `e15_lecture.txt` est écrit juste avant la lecture : commit, empreintes, graines, puis chaque étape avec son heure.
- **Le résultat principal est enregistré en premier** (épisodes, nuls, ajustements, verdicts de H86 et H84), avant H49, le CAC 40 et les paramètres 1990–2007.
- **Une erreur dans un secondaire est signalée** dans le journal et n'arrête pas les autres.
- **Panne technique** (coupure, mémoire) : la commande `reprise` n'est acceptée qu'avec le même commit, les mêmes empreintes et les mêmes graines, et si le test n'est pas « terminé sans erreur ». Elle doit retrouver le résultat principal déjà enregistré (1e-9), sinon elle s'arrête. Elle est notée dans le journal.
- **Toute autre relance demande un avenant écrit.**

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
| CAC 40 : daté depuis 1990, creux après 2007 seulement, nuls simulés de même ; intervalle centré ×1,75 | `episodes`, `secondaires` |
| Fenêtre de moins de 3 épisodes : pas rapportée seule, l'analyse continue | `mesures` |
| Ajustement à sa borne : gardé et signalé dans le verdict | `ajuster` |

## Choix confirmés par Victor (24/12/2026)
1. **CAC 40** : σ* = sa propre médiane 1990–2007. Fenêtres américaines : σ* du S&P 500, **12,68 %** (D19).
2. **1929–1932** : épisodes dont le creux tombe entre octobre 1929 et décembre 1932.
3. **Fermeture de 1914** : épisode dont le pic est au plus tard fin juillet 1914 et le creux après la réouverture. Les mois sans cotation sont absents de la datation : aucun prix n'est inventé.
4. **Les filtres de robustesse s'appliquent aussi aux histoires simulées**, aux mêmes dates.
5. **Rendement de Schwert** : le premier champ, dividendes compris, pour rester comparable à celui de French.
6. **10 000 tirages** pour l'intervalle de H86, contre 400 pendant la calibration.

7. **Nuls du CAC 40** : ajustés sur **toute la série datée** (1990–2026), comme les fenêtres américaines le sont sur la série qu'elles datent. Les paramètres 1990–2007 restent en secondaire.

## Contrôle de format, déjà passé (24/12/2026)
`python -m experiences.e15_test_final format`, sur le texte brut des trois vrais fichiers. Sortie : « conforme » ou « échec », rien d'autre. **Les neuf contrôles sont conformes** : nombre de lignes, nombre de champs, en-têtes, motif des nombres (sept décimales et partie entière nulle chez Schwert, donc des fractions ; pourcentages à deux chiffres au plus chez French ; clôtures positives pour le CAC 40).

## Répétitions, sans aucune réserve lue
**1. Lancement complet à taille réelle (24/12/2026).** Trois faux fichiers au format des vrais : 12 155 et 15 821 séances, samedis et fermeture de 1914 compris, 5 000 histoires par nul. C'est le programme du lancement, seuls les chemins et le contrôle git sont remplacés.
- Résultat principal enregistré après **86 secondes**.
- **Coupure brutale** du programme 25 secondes plus tard : le principal, H49 et une partie du CAC 40 étaient déjà sur le disque.
- Relance simple : **refusée**. Reprise : **acceptée**, principal retrouvé à l'identique, tout le reste terminé en 4 minutes.
- Le journal note la lecture, la reprise et la fin. Le GJR a été signalé à sa borne de persistance (0,999) sur les deux fenêtres : **cela peut aussi arriver sur la vraie réserve**, et ne change pas la règle.

**2. 120 fausses réserves** (`python -m experiences.e15_test_final repetition`, `e15_repetition.csv`) : 40 par monde, tirées du GJR 1990–2007, 300 histoires par nul. Refaite après les derniers changements : résultats identiques.

| Monde fabriqué | Effet moyen | Verdicts |
|---|---|---|
| Aucun effet ajouté | −0,02 | 38 « non soutenue », **2 « soutenue »** (5 % de fausses alertes) |
| Le timing coûte | −0,09 | 40 « soutenue » |
| Le timing aide | +0,07 | 40 « contredite » |

« En partie soutenue » n'est pas sorti ici ; ce cas est couvert par un test. **40 sur 40 n'est pas une puissance** : l'effet fabriqué est régulier, donc plus facile à voir qu'un effet réel. La puissance est celle d'[E45c](E45c_simulateur_final.md) (86 % à −0,10, 26 % à −0,05).

## Tests (`tests/test_e15_test_final.py`, 17)
- **Verrou** : chaque condition seule ; un vrai dépôt git jetable, où un écart de code commité après le commit cité est refusé.
- **Reprise** : refusée si le commit, une empreinte, une graine ou un nombre d'histoires change, ou si le test est terminé.
- **Panne provoquée dans le CAC 40** : signalée, le reste est enregistré, la reprise complète et retrouve le principal à l'identique.
- **Coupure en plein secondaire** : le principal est déjà sur le disque ; une reprise qui ne le retrouve pas s'arrête.
- **Format** : huit fichiers faux, chacun refusé pour la bonne raison ; un fichier changé ou mal formé ne consomme pas la lecture.
- **CAC 40** : l'épisode de 2008 est gardé, une baisse finie avant 2008 ne l'est pas, même tri dans les nuls.
- Lecture sans convertir un jour hors réserve ; structure et unité ; fermeture de 1914 ; frais à la main ; filtres, tranches et fenêtres de moins de 3 épisodes ; ajustement à sa borne ; quatre verdicts ; un coût et un gain fabriqués, bien retrouvés.

Les chemins des vraies réserves sont remplacés avant chaque test.

## Résultat
*(rempli après la lecture unique)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*
