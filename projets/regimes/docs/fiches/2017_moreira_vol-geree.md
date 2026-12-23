# Fiche de lecture — Moreira & Muir (2017), portefeuilles gérés par la volatilité

> **Accès au texte** : texte de la version de travail (conférence NBER), extrait localement ; lus : introduction, figure 3 (texte), §3.1 et §3.2.1, plan des coûts. Tableaux non relus un par un. La version publiée n'a pas été lue.

- **Référence complète** : Moreira, A. & Muir, T. (2017). *Volatility-Managed Portfolios*. Journal of Finance 72(4), 1611–1644.
- **Lien** : https://conference.nber.org/conf_papers/f88104/f88104.pdf (version lue) ; NBER w22208
- **Lu le** : 23/12/2026 · **Pistes concernées** : NP-61 (H86), FAI-05, référence de production

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Réduire l'exposition quand la variance récente est haute améliore-t-il les portefeuilles de facteurs ? |
| Données et période | Marché et facteurs américains, 1926–2015 pour le marché (mensuel, variance quotidienne du mois précédent). |
| Méthode (détecteur, stratégie, allocation) | Poids = c / variance réalisée du mois précédent ; c égalise la variance sur tout l'échantillon. |
| Coûts inclus ? Lesquels ? | Oui, en robustesse (§3.2.5, tableau 8). |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Constante c fixée ex post (biais relevé par Liu, Tang et Zhou 2019 et Cederburg et al. 2020). |
| Délai d'exécution modélisé ? | Rééquilibrage mensuel sur le mois précédent. |
| Nombre de variantes testées (déclaré ou estimé) | Une dizaine de facteurs, plusieurs versions. |
| Résultat principal (chiffré) | Bêta de la stratégie marché : 0,83 hors récession, 0,32 en récession (§3.2.1). Après un choc de variance, l'exposition optimale passe de 1 à 0,6 et reste sous 1 environ 18 mois (§3.1). |
| Ce qui est reproductible chez moi | Oui (notre ciblage : volatilité, plafond à 1, sans constante ex post). |
| Doutes, angles morts, signes de surapprentissage | Raisonnement sur le Sharpe et les récessions NBER, pas sur des baisses datées ni sur l'exposition moyenne égale. |
| Ce que j'en retiens pour le projet | Ils affirment que la stratégie **sort au krach et rachète quand la volatilité retombe, en captant une grande partie du rendement attendu**. H86 dit autre chose, sur un autre objet : à l'intérieur d'une baisse datée, ces mouvements coûtent. À citer comme thèse opposée. |

**Verdict** : preuve solide sur le Sharpe de facteurs, dans l'échantillon ; aucune mesure du timing à l'intérieur des baisses.
