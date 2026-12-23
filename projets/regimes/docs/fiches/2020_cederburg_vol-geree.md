# Fiche de lecture — Cederburg, O'Doherty, Wang & Yan (2020), portefeuilles gérés par la volatilité

> **Accès au texte** : texte intégral (PDF auteur), extrait localement ; lus : résumé, introduction, construction (éq. 1–2), conclusion (§5). Les tableaux détaillés n'ont pas été relus un par un.

- **Référence complète** : Cederburg, S., O'Doherty, M. S., Wang, F. & Yan, X. S. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics 138(1), 95–117.
- **Lien** : https://doi.org/10.1016/j.jfineco.2020.04.015 (PDF auteur : lehigh.edu/~xuy219/research/COWY.pdf)
- **Lu le** : 20/12/2026 · **Pistes concernées** : Référence de production (ciblage de vol), FAI-05, DEC-02

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Les portefeuilles gérés par la volatilité (Moreira-Muir 2017) battent-ils leur version non gérée pour un investisseur en temps réel ? |
| Données et période | 103 stratégies actions (facteurs et anomalies), rendements mensuels, **marché américain d'août 1926 à 2016** ; variance réalisée calculée sur les rendements quotidiens du mois précédent. |
| Méthode (détecteur, stratégie, allocation) | Poids = c* / variance réalisée du mois t−1 (éq. 1) ; c* égalise la variance totale de l'échantillon, donc fixé ex post. Comparaison directe (Sharpe) et régressions de couverture (« spanning », éq. 2), puis versions hors échantillon de ces régressions. |
| Coûts inclus ? Lesquels ? | Non central ; l'argument porte sur l'instabilité, pas sur les coûts (non vérifié en détail). |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Oui : versions en temps réel des stratégies combinées ; c'est le cœur du papier. |
| Délai d'exécution modélisé ? | Rééquilibrage mensuel sur la variance du mois t−1. |
| Nombre de variantes testées (déclaré ou estimé) | 103 stratégies × 2 approches (directe, combinée) ; bootstrap à 10 000 tirages pour la distribution du nombre de succès. |
| Résultat principal (chiffré) | Comparaison directe : la version gérée fait mieux dans 53 cas sur 103, à peu près une fois sur deux. Les alphas positifs des régressions de couverture ne survivent pas hors échantillon, à cause de l'instabilité des coefficients (résumé, §5). |
| Ce qui est reproductible chez moi | Notre ciblage n'utilise pas de constante ex post (cible = médiane d'entraînement) : il correspond à leur « investissement direct ». |
| Doutes, angles morts, signes de surapprentissage | Facteurs mensuels, pas indices quotidiens ; résultat sur le Sharpe, pas sur le drawdown. |
| Ce que j'en retiens pour le projet | Le ciblage de volatilité n'est pas un gain général : il améliore à peu près une stratégie sur deux. Cohérent avec E12 (timing net sur 3 marchés sur 8 en CDaR). |

**Verdict** : preuve solide (103 stratégies, temps réel, revue de premier rang) contre l'idée d'un gain général du ciblage ; ne dit rien directement du drawdown.
