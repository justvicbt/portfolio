# E14 — Test conjoint multi-marchés : le JM ajoute-t-il, en moyenne, quelque chose au ciblage ?

Code : [`experiences/e14_conjoint.py`](../../experiences/e14_conjoint.py) · Tests : [`tests/test_e14_conjoint.py`](../../tests/test_e14_conjoint.py) · Données brutes : [`e14_ic.csv`](e14_ic.csv), [`e14_par_marche.csv`](e14_par_marche.csv), [`e14_dependance.csv`](e14_dependance.csv), [`e14_verdict.csv`](e14_verdict.csv) · Protocole préenregistré : [`E14_conjoint.md`](../../docs/protocoles/E14_conjoint.md) (commit `915e540`, validé par Victor le 20/12/2026)

## Question

E10 comptait les marchés un par un : l'écart de drawdown JM × ciblage − ciblage était positif sur 8 marchés sur 8 en estimation ponctuelle, sans aucun IC significatif (piste R34). Un seul test conjoint, qui garde la dépendance entre marchés, dit-il que le JM × ciblage réduit en moyenne le risque de drawdown ? (H50)

## Protocole

- 8 marchés déjà vus (confirmatoire), fenêtre commune 2008-01-01 → 2024-09-27, calendrier commun (jour férié = rendement nul).
- Statistique : Δ̄ = moyenne sur les 8 marchés de CDaR 95 % (JM × vol) − CDaR 95 % (vol), 10 pb.
- IC à 95 % par bootstrap conjoint : blocs de 60 jours, les mêmes dates pour tous les marchés et les deux stratégies, 2 000 tirages.
- Puissance calculée avant : effet minimal détectable de 19 à 25 points. Prédiction : réfutée (absence de preuve), pour un effet plausible d'environ +6,5 points.
- Garde-fou : chaque marché redonne les chiffres d'E04 ou d'E10 à 1e-9 près sur sa période publiée. Il a passé.

## Résultats

**H50 : RÉFUTÉE.** Δ̄ = **+6,7 points**, IC à 95 % **[−3,3 ; +21,0]** : l'IC contient zéro. La prédiction est confirmée, y compris l'ordre de grandeur de l'estimation ponctuelle.

| Bootstrap | IC à 95 % de Δ̄ |
|---|---|
| **Blocs fixes de 60 jours (principal)** | **[−3,3 ; +21,0]** |
| Stationnaire, 60 jours en moyenne | [−2,9 ; +22,6] |
| Blocs fixes de 20 jours | [−2,9 ; +21,1] |
| Blocs fixes de 120 jours | [−4,2 ; +22,7] |
| Blocs fixes de 250 jours | [−4,7 ; +22,1] |

**Écart de CDaR par marché** (JM × vol − vol, points) : Nasdaq-100 +2,6 · S&P 500 +3,5 · DAX +6,2 · Nikkei +5,3 · FTSE −1,5 · **Hang Seng +27,2** · TSX +5,7 · SMI +4,7.

**Dépendance des séries d'écarts entre marchés** : corrélation moyenne 0,34 le même jour, 0,51 corrigée des retards, 0,47 en hebdomadaire, soit environ 1,9 marché indépendant sur 8.

## Ce que disent les chiffres

1. **Le « 8 sur 8 » d'E10 ne survit pas au test conjoint.** Une fois la dépendance entre marchés prise en compte, l'écart moyen n'est pas distinguable de zéro. R34 est fermée.
2. **Le Hang Seng porte la moyenne** : sans lui, l'écart moyen des 7 autres marchés tombe à environ +3,8 points (calcul descriptif fait après coup, aucun essai compté). C'est le marché où le ciblage seul a le plus souffert (baisse lente de 2018–2024, E10 et E12).
3. **Le verdict ne dépend pas de la taille des blocs** (20 à 250 jours, fixes ou stationnaires) : la borne basse reste entre −2,9 et −4,7 points.
4. **Ce n'est pas une preuve que le JM n'apporte rien** : avec un effet minimal détectable de 19 à 25 points, un vrai gain de quelques points resterait invisible. Le résultat est une absence de preuve, comme écrit d'avance.

## Revue du backtest (avant d'y croire)

1. **Anticipation** : positions d'E09/E10, chaîne auditée ; aucun nouveau signal. ✔
2. **Coûts** : 10 pb, comme les résultats comparés. ✔
3. **Essais multiples** : préenregistré, validé ; 1 essai (123 → 124), budget restant 76. ✔
4. **Statistiques** : bootstrap conjoint qui garde la dépendance dans le temps et entre marchés ; plusieurs tailles de blocs, même verdict. ✔
5. **Référence** : c'est le sujet (JM × vol contre vol seul). ✔
6. **Placebo** : sans objet.
7. **Robustesse** : 8 marchés, mais environ 1,9 marché indépendant ; fenêtre raccourcie à septembre 2024.
8. **Concentration** : un marché (Hang Seng) apporte plus de la moitié de l'écart moyen. ✘ (limite)
9. **Réalisme** : indices de prix, cash à 0 % (seuls les États-Unis ont été vérifiés en rendement total, E13).

**Verdict de la revue : tient** (réfutée au sens d'une absence de preuve).

## Limites

- Faible puissance (MDE de 19 à 25 points).
- Données déjà vues ; fenêtre commune raccourcie à 2024-09-27.
- Jours fériés traités comme des rendements nuls.
- Bootstrap d'une mesure de chemin (CDaR) : indicatif.
- Le calcul « sans le Hang Seng » est descriptif, fait après coup.
