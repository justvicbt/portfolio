# Fiche de lecture — Wang & Yan (2021), volatilité baissière et portefeuilles gérés

> **Accès au texte** : texte intégral (PDF auteur), extrait localement ; lus : résumé, définition de la volatilité baissière, §3.1.2 (coûts), conclusion (§4).

- **Référence complète** : Wang, F. & Yan, X. S. (2021). *Downside risk and the performance of volatility-managed portfolios*. Journal of Banking and Finance 131, 106198.
- **Lien** : https://doi.org/10.1016/j.jbankfin.2021.106198 (PDF auteur : lehigh.edu/~xuy219/research/Downside.pdf)
- **Lu le** : 20/12/2026 · **Pistes concernées** : NP-27 (variante Wang-Yan, H58 v2), NP-17

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Mettre à l'échelle par la volatilité baissière plutôt que totale améliore-t-il les portefeuilles gérés par la volatilité ? |
| Données et période | 9 facteurs actions et 94 anomalies, rendements mensuels, **marché américain d'août 1926 à 2018**. *(Période complétée le 24/12/2026.)* |
| Méthode (détecteur, stratégie, allocation) | Volatilité baissière du mois = écart des seuls rendements quotidiens négatifs du mois ; s'il y en a moins de 3, on prend les rendements négatifs des mois t et t−1. Mise à l'échelle par la volatilité réalisée retardée (pas la variance), pour des poids moins extrêmes. |
| Coûts inclus ? Lesquels ? | Discutés (§3.1.2) : l'avantage sur la volatilité totale tient à faibles coûts et disparaît à coûts élevés (conclusion). |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Oui : comparaisons directes, régressions de couverture et stratégies en temps réel ; les stratégies en temps réel à poids fixes font mieux. |
| Délai d'exécution modélisé ? | Mensuel, volatilité du mois précédent. |
| Nombre de variantes testées (déclaré ou estimé) | 9 facteurs + 94 anomalies ; plusieurs approches (couverture, Sharpe, temps réel). |
| Résultat principal (chiffré) | La mise à l'échelle par la volatilité baissière fait nettement mieux que par la volatilité totale ; la différence vient du timing de rendement (la volatilité baissière prédit négativement les rendements futurs). Chiffres par tableau non relevés ici. |
| Ce qui est reproductible chez moi | Oui, en adaptant au quotidien : semi-volatilité des rendements négatifs sur une fenêtre glissante (à documenter, la version publiée est mensuelle). |
| Doutes, angles morts, signes de surapprentissage | Mensuel sur facteurs, pas quotidien sur indices ; l'avantage disparaît avec des coûts élevés ; semi-variance plus bruitée en quotidien. |
| Ce que j'en retiens pour le projet | C'est la variante publiée à prendre pour E22 (NP-27) au lieu d'une règle maison ; adapter la fenêtre au quotidien et l'annoncer comme adaptation. |

**Verdict** : preuve solide sur facteurs mensuels ; à répliquer, pas à supposer, sur indices quotidiens.
