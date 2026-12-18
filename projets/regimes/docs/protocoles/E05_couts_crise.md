# E05 — Coûts de transaction dépendant du régime

- **Hypothèse** : H10 · **Piste** : P13 · **Statut** : brouillon

## Question
Les détecteurs tradent surtout pendant les crises, quand les spreads sont les plus larges. Que reste-t-il de l'avantage avec des coûts réalistes en crise ?

## Méthode
- Coût de base : 10 pb par changement de position.
- **Coût conditionnel** : coût = base × m(t), où m(t) dépend de la volatilité réalisée sur 20 jours (connue en t) :
  - m = 1 sous le 75e centile historique (calculé sur l'entraînement) ;
  - m = 2 entre le 75e et le 95e ;
  - m = 4 au-delà du 95e.
- Variante dure : m = 3 en permanence (stress du plan v2 : coûts doublés, puis triplés).
- Idéalement, calibrer m sur des spreads observés (ETF QQQ et SPY en 2008 et mars 2020). Source à trouver : voir [`donnees.md`](../donnees.md).

## Variantes et nombre d'essais
Concurrents d'E04 × 3 régimes de coûts (constant, conditionnel, ×3) = 21 (+21 au journal).

## Métriques
- **Principale** : réduction du drawdown par rapport au buy & hold sous coûts conditionnels.
- Secondaires : Sharpe net, coût total payé par an.

## Critère de décision
- **H10 non réfutée** si, sous coûts conditionnels, le détecteur conserve au moins la moitié de sa réduction de drawdown.
- **Réfutée** sinon.

## Résultat
*(à remplir)*
