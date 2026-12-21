# DEC-01 — Loi de la protection du ciblage, vérifiée sur données simulées (avant toute lecture des épisodes)

*`python -m experiences.dec01_simulation` · formule : `outils/protection.py` (figée par ce commit) · **aucun épisode
observé n'est lu** ; les mondes simulés utilisent les paramètres GARCH et GJR d'entraînement et un calendrier synthétique.*

## La formule
Au début d'un épisode de T jours, la volatilité passe de σ0 à σ1. L'estimateur EWM (span 20, constante de temps
τ = 9.99 jours) suit avec retard ; l'exposition min(1, σ*/σ_est) est appliquée deux jours plus tard. Part de perte
évitée : S = 1 − exposition moyenne sur l'épisode. Entrées : σ0 (vol EWM au pic), σ1 (vol réalisée de l'épisode),
T (jours), σ* (cible d'entraînement). Aucun paramètre ajusté.

## 1. Exactitude (300 épisodes artificiels par ligne, stratégie réelle du projet, coûts compris)
 sigma0  sigma1   T  perte  formule  formule_composee  realisee_mediane  realisee_moyenne
   0.12    0.12 120  -0.20    0.000             0.000             0.000            -0.000
   0.12    0.40  40  -0.30    0.524             0.479             0.461             0.483
   0.12    0.40 200  -0.40    0.605             0.543             0.537             0.566
   0.20    0.60  15  -0.25    0.584             0.549             0.530             0.540
   0.10    0.25 300  -0.35    0.385             0.335             0.300             0.294

## 2. Forme (σ0 = σ* = 15 %)
           σ1/σ0 = 1  σ1/σ0 = 1.5  σ1/σ0 = 2  σ1/σ0 = 3  σ1/σ0 = 5
T (jours)                                                         
5                0.0        0.057      0.113      0.208      0.329
10               0.0        0.127      0.228      0.368      0.517
20               0.0        0.202      0.334      0.492      0.642
40               0.0        0.261      0.410      0.574      0.717
80               0.0        0.297      0.455      0.620      0.758
160              0.0        0.315      0.477      0.643      0.779
320              0.0        0.324      0.489      0.655      0.790

Pour σ0 et σ1 donnés, S croît avec T : la formule seule ne fait pas culminer la protection à vitesse intermédiaire.
Le « pic à vitesse intermédiaire » du dossier ne peut venir que du lien entre T et σ1 dans les vrais épisodes (krachs
rapides à fort choc, baisses lentes à faible choc).

## 3. Pouvoir explicatif dans des mondes simulés (100 histoires de 1990–2026 par nul, 8 marchés)
R² hors échantillon : constante = part réalisée moyenne des épisodes dont le pic est en 1990–2007 ; évaluation sur les
épisodes dont le pic est en 2008–2026 (même découpage que prévu pour E28).

| Monde | Épisodes par histoire | Corrélation prédite-réalisée | R² hors échantillon (médiane) | Écart-type | Erreur absolue, formule | Erreur absolue, constante |
|---|---|---|---|---|---|---|
| GARCH | 79 | 0.54 | 0.56 | 0.24 | 0.079 | 0.135 |
| GJR | 76 | 0.14 | 0.45 | 0.24 | 0.097 | 0.145 |

## Ce que j'en retiens (avant toute lecture des épisodes observés)
- **La formule du dossier (linéaire) surestime la protection** de 0,04 à 0,09 pour des pertes de 20 à 40 % : elle ignore la composition des rendements. La version **composée**, S = 1 − ((1 + perte)^w̄ − 1)/perte, où « perte » est la perte du buy & hold sur l'épisode (un descripteur réalisé, comme σ1 et T), ramène l'écart à 0,01–0,04 ; le reste vient du bruit de l'estimateur EWM (Jensen), ignoré.
- Dans les mondes simulés, la version linéaire donne un R² hors échantillon médian de 0,48 (GARCH) et 0,19 (GJR) ; la version composée, **0,56 et 0,45**. **La version composée est celle qui est figée** pour E28.
- **Attention** : la corrélation de Pearson prédite-réalisée reste basse dans le monde GJR (0,14) malgré un bon R² médian. Quelques épisodes à petite perte du buy & hold donnent des parts évitées extrêmes (dénominateur proche de zéro). E28 doit fixer d'avance comment les traiter, ou rapporter l'erreur absolue en co-principale.
- **Effet plausible pour la puissance d'E28** : R² hors échantillon d'environ 0,45 (monde GJR), avec un écart-type de 0,24 entre histoires.
- **Ce que j'ai déjà vu des épisodes observés** (à déclarer dans E28) : les résumés d'E21 (part évitée médiane de 0,12 pour les chocs forts et de 0,03 pour les faibles ; les cinq plus forts et les quatre plus faibles chocs). Je n'ai pas calculé la formule sur ces épisodes.
