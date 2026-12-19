---
name: revue-backtest
description: Revue critique d'un résultat de backtest avant d'y croire, avec une liste de contrôle (anticipation, coûts, essais multiples, robustesse, statistiques, référence). À utiliser quand un résultat semble bon, avant de l'écrire dans un README, ou quand Victor demande « est-ce que ce résultat tient ? ».
argument-hint: "<expérience ou fichier de résultats>"
---

# Revue d'un backtest

Réponds point par point, avec preuve (chiffre, fichier:ligne ou commande lancée). Un seul « non » sérieux suffit à suspendre la conclusion.

1. **Anticipation** : la skill `audit-anticipation` a-t-elle été passée ? Le test de troncature existe-t-il et passe-t-il ?
2. **Coûts** : inclus ? Le résultat tient-il à coûts ×2 et ×3, et avec des coûts plus élevés en crise (protocole E05) ?
3. **Essais multiples** : combien de variantes au journal ? Quel est le Deflated Sharpe Ratio ? Le protocole a-t-il été préenregistré ?
4. **Statistiques** : écart apparié avec IC à 95 % contre la référence ? Résultat stable avec des blocs de 60 et 120 jours ?
5. **Référence** : bat-il le buy & hold, la règle 200 jours **et** le ciblage de volatilité seul (protocole E04) ?
6. **Placebo** : bat-il des régimes aléatoires de même durée (protocole E03) ?
7. **Robustesse** : paramètres voisins (plateau ou pic ?), autres marchés (au moins 2), sous-périodes (avec et sans 2008, avec et sans 2020) ?
8. **Concentration** : quelle part du gain vient des 2 ou 3 meilleurs épisodes ?
9. **Réalisme** : exécution le lendemain, actif investissable (ETF plutôt qu'indice), dividendes, fiscalité ?

Conclus par : **tient / tient sous réserve de … / ne tient pas**. Ajoute les réserves dans la section « Limites » du README concerné.
