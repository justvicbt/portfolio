# E44 — Deux vitesses et Wang-Yan battent-elles le ciblage à exposition égale ?

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer l'expérience sur les données de test. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 22/12/2026. Origine : revue critique n°5 (21/12/2026), NP-52 et FAI-49. Données déjà vues ; complète E20 et E22 **sans changer leurs verdicts**. **Statut : en attente de la validation finale de Victor.**
- **Hypothèse** : **H82** ([registre](../hypotheses.md)) : *à exposition moyenne égale, la défense à deux vitesses a une meilleure CDaR que le ciblage multiplié par une constante.*
- **Maillon du fil rouge** : 5 (peut-on faire mieux que la règle simple ?). **Papier** : P2.

## Question
Le gain de CDaR de la défense à deux vitesses (+5,1 points dans E20) survit-il quand on la compare à un ciblage simplement réduit, de même exposition moyenne ?

## Données
7 marchés (Nasdaq-100 retiré, FAI-33), 2008-01-01 au 2026-12-16, calendrier commun, 10 pb. Positions et rendements : code d'E20 et d'E22, inchangé. Réserves non chargées.

## Méthode
- **Contrôle** : k × ciblage, un k par marché, tel que l'exposition moyenne sur la fenêtre égale celle de la variante. k lit toute la fenêtre de test : c'est un **comparateur, pas une stratégie** (comme les placebos d'E12). Son rendement net est k fois celui du ciblage, coûts compris.
- **Statistique principale, unique** : moyenne sur les 7 marchés, à poids égaux, de CDaR 95 % (deux vitesses) − CDaR 95 % (contrôle).
- **IC à 95 %, percentile**, par blocs circulaires de 60 jours, mêmes jours pour tous les marchés ; 2 000 tirages ; graine d'E22 (20261228). k est gardé fixe dans le bootstrap. L'IC basique n'est pas rapporté : la revue n°5 mesure sur simulé qu'il ne couvre que 67 à 79 % (FAI-48).
- **Garde-fou** : les écarts bruts, sans contrôle, doivent redonner ceux d'E20 et d'E22 (tolérance 1e-9). Sinon : arrêt et avenant écrit.

## Variantes et nombre d'essais
Deux statistiques conjointes sur un univers fixé : **2 essais** selon D14 (compteur 148 → 150, reste 50). Selon l'ancien comptage, par marché, ce serait 14. Tests : **+1** (H82).

## Secondaires déclarés
- **Wang-Yan** contre son propre contrôle (estimation, sans verdict d'hypothèse). Là où son exposition dépasse celle du ciblage, k peut dépasser 1.
- Part du gain brut due à la prudence seule : CDaR (contrôle) − CDaR (ciblage).
- **Exposition moyenne d'E20, jamais publiée** ; k minimal et maximal.
- Rendement annuel, variante − contrôle et variante − ciblage.
- **Non repris** : le placebo par blocs de l'état de tendance, suggéré par la revue. Le contrôle à exposition égale répond déjà à la question, et cela ajouterait une lecture du test.

## Puissance (entraînement 1990–2007, `python -m experiences.e44_exposition_egale puissance`)

| Variante | Exposition (ciblage 0,82) | Écart brut | Dû à la prudence seule | **Écart à exposition égale** | Écart-type | MDE | Puissance sans prudence | **Puissance, règle v2** |
|---|---|---|---|---|---|---|---|---|
| Deux vitesses | 0,68 | +18,5 pt | +6,4 pt | **+12,1 pt** | 3,3 pt | 9,4 pt | 95 % | **22 %** |
| Wang-Yan | 0,80 | +4,8 pt | +0,7 pt | **+4,1 pt** | 1,5 pt | 4,2 pt | 80 % | **15 %** |

- **Règle v2 (NP-45)** : puissance sous 80 % après prudence, donc **estimation**. « Non démontrée » voudra dire « puissance insuffisante ».
- Sur l'entraînement, un tiers du gain brut de la défense à deux vitesses vient de la prudence. Dans la simulation de la revue, sans prévisibilité, la prudence seule faisait mieux que la variante (6,6 points contre 1,9). La baisse lente de 2000–2002, favorable à la tendance, y pèse lourd.

## Critère de décision (fixé à l'avance)
- **H82 démontrée** si la borne basse de l'IC est positive ; **contredite** si la borne haute est négative ; **non démontrée** sinon, avec la borne haute.
- **Conséquence écrite d'avance** : si l'écart estimé est **négatif ou nul**, H55 v2 sort du test final. S'il est positif sans être démontré, H55 v2 y reste comme estimation, mesurée à exposition égale.

## Prédiction
- **Deux vitesses** : écart entre −3 et +4 points, IC contenant zéro. La prudence expliquerait plus de la moitié des +5,1 points d'E20.
- **Wang-Yan** : écart entre 0 et +3 points, IC contenant zéro.
- **Probabilités** : H82 démontrée 5 % ; non démontrée 90 % ; contredite 5 %. Écart estimé négatif ou nul : 40 %.
- **Prédiction de la revue n°5** (transmise par Victor le 22/12/2026) : écart proche de zéro, entre −4 et +3 points ; démontrée 3 %, non démontrée 89 %, contredite 8 % ; écart négatif ou nul : 50 %.

## Tests écrits avant le lancement (données simulées, `tests/test_e44_exposition_egale.py`)
- **Test du test** : une variante qui ne fait que réduire le ciblage gagne en CDaR brute, mais exactement zéro à exposition égale ; une variante qui évite vraiment des jours de baisse gagne encore.
- Expositions égalisées marché par marché ; verdicts ; verrou.
- Les positions sont celles d'E20 et d'E22, déjà couvertes par leurs tests de troncature.

## Risques et biais connus
- **Données déjà vues**, et résultat d'E20 connu.
- **k fixé sur toute la fenêtre** : avantage au contrôle, qui connaît l'exposition moyenne à venir. L'incertitude sur k n'est pas dans l'IC. Selon la revue n°5, recalculer k à chaque tirage change peu l'erreur type (3,2 points contre 3,1) ; contrôle non refait ici.
- **Wang-Yan** est mensuelle, le ciblage quotidien : la comparaison mélange la règle et la fréquence (limite d'E22).

## Résultat
*(rempli après l'expérience)*

## Écarts au protocole
*(tout changement après le lancement, avec la raison)*
