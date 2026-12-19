# E11 — Forward test du ciblage de volatilité sur le S&P 500 (8 semaines, simulation maison)

*Protocole préenregistré : ce fichier est rempli et commité **avant** la première séance du forward test. Après le démarrage, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 19/12/2026. Choix de Victor du 19/12/2026 : S&P 500 ; simulation maison (pas de broker) ; 8 semaines ; arrêt sur l'enveloppe simulée. **Statut : validé par Victor le 19/12/2026, avant le démarrage** (protocole commité tel quel en `b44bfe1`, seule cette ligne a changé). Exécution quotidienne : tâche planifiée macOS autorisée par Victor le 19/12/2026.
- **Hypothèse testée** : **H45** ([registre](../hypotheses.md)) : *les signaux calculés en direct sont identiques aux signaux recalculés par le backtest.* H44 (glissement d'exécution) ne peut pas être testée sans broker : elle reste pour la phase suivante.
- **Plan** : F, étape F2 ([plans](../plans.md)) ; pistes R35 et R36 ([pistes](../pistes.md)).

## Question
La chaîne du ciblage de volatilité, qui a tenu dans tous les backtests (E04, E05, E09, E10), produit-elle **en direct**, jour après jour, exactement les positions que le backtest aurait calculées ? Et le pipeline tient-il 8 semaines (données manquantes, jours fériés, révisions de données, oublis) ?

## Ce que ce test peut et ne peut pas mesurer
- **Il mesure la fidélité** : signal en direct contre signal recalculé, fiabilité du pipeline, comportement sur les jours fériés et les révisions de données.
- **Il ne mesure pas l'avantage.** Avec un Sharpe de 0,6, atteindre t = 2 demande environ (2 / 0,6)² ≈ 11 ans. Sur 40 séances, la performance est du bruit : elle est rapportée mais **ne sert à aucune décision**, sauf l'arrêt de sécurité ci-dessous.
- Conséquence pour le critère F4 du plan (« un détecteur n'entre en production que s'il bat la référence en forward ») : il est presque inatteignable sur des durées raisonnables. Sa reformulation est une décision séparée, à prendre par Victor ; elle ne dépend pas de ce test.

## Hypothèse et prédiction
- **Prédiction : H45 non réfutée** (aucun écart non expliqué), au plus 2 séances rattrapées sur 40, pas d'arrêt sur l'enveloppe.
- Risque le plus probable selon moi : une **révision de données** par Yahoo (clôture corrigée après coup) ou un oubli d'exécution. Les deux sont prévus et comptés ci-dessous.

## Données
- **S&P 500** (`^GSPC`), clôtures journalières, Yahoo, API « chart » (la même source qu'E09 et E10), téléchargées à chaque exécution, **sans cache**. Chaque téléchargement est gardé tel quel dans `data/forward/` (non versionné), et son empreinte SHA-256 est notée dans le journal.
- **Indice de prix, pas un ETF** : sans dividendes ni frais. Le passage à un ETF (et H44) appartient à la phase suivante.
- **Le CAC 40 reste réservé au test final.**

## Méthode
- **Stratégie, sans aucun changement** : ciblage de volatilité d'E04/E09, `w_t = min(1, σ* / σ̂_t)`, σ̂ = volatilité EWM (span 20) annualisée des rendements jusqu'à t.
- **Cible fixée dans ce protocole** : **σ\* = 0,12676217727911626** (12,68 % par an), la médiane d'entraînement 1990–2007 d'E09. Le script la recalcule à chaque exécution et **s'arrête si elle diffère de plus de 1e-12** (signe d'une révision des données d'entraînement).
- **Calendrier** : décision à la clôture de t, position prise à la clôture de la séance suivante, donc appliquée au rendement de t+2 (comme `appliquer` dans E04). Coût de 10 pb × |Δposition|.
- **Exécution quotidienne** : `python -m experiences.e11_forward jour`, lancé chaque matin (heure de Paris) du mardi au samedi. Il :
  1. télécharge l'historique complet, garde le fichier brut et son empreinte ;
  2. vérifie la cible σ\* ;
  3. calcule `w_t` pour la dernière clôture et l'ajoute au journal versionné `resultats/forward/journal_signaux.csv`, avec l'heure du calcul, la version du code (commit git) et l'empreinte des données ;
  4. **recalcule toute la série de poids** et la compare à chaque ligne déjà journalisée (contrôle de H45) ;
  5. met à jour le portefeuille papier et son drawdown depuis le début.
- **« En direct »** : un signal de la clôture t est en direct s'il est journalisé **avant la clôture de la séance suivante** (16 h à New York), c'est-à-dire avant le moment où il aurait fallu passer l'ordre. Une séance journalisée plus tard est **rattrapée** : elle compte dans le portefeuille, mais pas comme un signal en direct.
- **Écart et explication** : pour chaque séance journalisée, si |w journalisé − w recalculé| > 1e-9 :
  - **expliqué** si une clôture utilisée a changé entre les deux téléchargements (révision de données, prouvée par les fichiers bruts) ;
  - **non expliqué** sinon.
- **Démarrage** : la première séance dont la clôture suit la validation du protocole et l'installation de l'exécution quotidienne. **Durée : 40 séances de décision** (environ 8 semaines, fêtes de fin d'année comprises).
- **Portefeuille papier** : départ à 100, en cash avant la première exécution (le coût d'entrée est payé).

## Enveloppe simulée (calculée avant le démarrage, sur l'entraînement seul)
Rendements nets du ciblage de volatilité sur le S&P 500, 1990–2007 (10 pb, délai D+1). Bootstrap par blocs de 20 séances, 10 000 chemins de 40 séances, graine 20261219 (code : `e11_forward.enveloppe`).

| Sur 40 séances | Valeur |
|---|---|
| Drawdown maximal médian | −3,8 % |
| **Pire cas sur 20 (5e centile)** | **−9,0 %** |
| Pire cas sur 100 (1er centile) | −12,1 % |
| Rendement médian | +1,1 % |
| Chemins perdants | 40 % |

## Variantes et nombre d'essais
Une seule variante : le ciblage de volatilité sur le S&P 500, sur des données nouvelles. **1 essai**, compté au journal à la fin (compteur 99 → 100).

## Métriques
- **Principale (une seule)** : le **nombre d'écarts non expliqués** entre le signal journalisé et le signal recalculé (H45).
- **Secondaires** : nombre de séances rattrapées ; nombre d'écarts expliqués (révisions de données) ; incidents (téléchargement raté, données absentes) ; rendement, drawdown et position moyenne du portefeuille papier, comparés à l'enveloppe ; écart avec le buy & hold sur la même période (rapporté, sans IC significatif possible sur 40 séances).

## Critère de décision (fixé à l'avance)
- **Arrêt immédiat, H45 réfutée** : un seul écart non expliqué. On cherche la cause avant toute suite.
- **Arrêt de sécurité** : drawdown du portefeuille papier depuis le début inférieur à **−9,0 %** (pire cas sur 20 de l'enveloppe). Ce n'est pas une preuve de bug : cela arrive 1 fois sur 20 avec une stratégie correcte. On analyse avant de reprendre.
- **Pipeline non fiable (non concluant)** : plus de 4 séances rattrapées sur 40 (moins de 90 % en direct). Le forward est à refaire après correction.
- **Succès de F2** : 40 séances, 0 écart non expliqué, au moins 36 en direct, aucun arrêt. Alors seulement, Victor décide du passage au micro-capital (D3 broker, D5 capital, limites en code de R36). Ce passage n'est pas automatique.

## Tests à écrire avant le démarrage (données simulées uniquement)
- **Troncature du poids** avec l'outil d'E08 (déjà couvert par l'audit pour le ciblage de vol ; refait ici sur la fonction du script, avec la cible fixe).
- **Journal** : une deuxième exécution le même jour n'ajoute pas de ligne ; une séance manquée est ajoutée comme « rattrapée ».
- **Écart** : sur deux téléchargements simulés, une clôture modifiée donne un écart « expliqué » ; un poids modifié à données égales donne un écart « non expliqué » (test du test).
- **En direct** : la limite de la séance suivante (16 h à New York) est respectée, fuseau compris.
- **Portefeuille** : position appliquée au rendement de t+2 et coût sur |Δposition|, comme `appliquer` et `rendements`.
- **Verrou** : le script refuse de tourner tant que la ligne de statut de ce protocole n'est pas validée.

## Risques et biais connus
- **Dépendance à Yahoo** : API non officielle, qui peut changer ou corriger des données. C'est justement ce que le test doit révéler.
- **Exécution sur le Mac de Victor** : si la machine est éteinte, la séance est rattrapée. L'installation de l'exécution quotidienne (tâche planifiée macOS) est hors du dossier du projet et demande l'accord de Victor.
- **Pas d'ordre réel** : ni glissement, ni refus d'ordre, ni frais réels. H44 reste à tester.
- **Indice, pas ETF** : l'écart de suivi d'un ETF n'est pas mesuré.
- **Enveloppe calculée sur 1990–2007** : elle ne contient ni 2008 ni 2020. Une crise réelle pendant les 8 semaines peut la dépasser sans bug.

## Résultat
*(rempli à la fin du forward test)*

## Écarts au protocole
- **19/12/2026, après la séance 1 (accord de Victor)** : exécution quotidienne **tous les jours à 7 h 30** au lieu du mardi au samedi. Raison : macOS ne rattrape pas une exécution manquée si le Mac est éteint. Sans exécution le dimanche et le lundi, un week-end Mac éteint ferait journaliser la clôture du vendredi le mardi, après sa limite (lundi 16 h à New York), donc comme « rattrapée ». Les exécutions en plus n'ajoutent jamais de séance déjà journalisée. Aucun effet sur la méthode, les seuils ni les critères.
