# Fiche de lecture — Harvey, Hoyle, Korgaonkar, Rattray, Sargaison & Van Hemert (2018), l'effet du ciblage de volatilité

> **Accès au texte** : texte intégral (PDF auteur), extrait localement ; lus : introduction, données, construction de la mise à l'échelle, coûts. Les exhibits chiffrés n'ont pas été relus un par un.

- **Référence complète** : Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. & Van Hemert, O. (2018). *The impact of volatility targeting*. Journal of Portfolio Management 45(1), 14–33.
- **Lien** : https://doi.org/10.3905/jpm.2018.45.1.014 (PDF : people.duke.edu/~charvey)
- **Lu le** : 20/12/2026 · **Pistes concernées** : Référence de production, DEC-03 (effet de levier), FAI-05

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Quel est l'effet du ciblage de volatilité sur le Sharpe et les queues de distribution, actif par actif et pour des portefeuilles ? |
| Données et période | Plus de 60 actifs en quotidien, dès juillet 1926 pour les actions américaines (Kenneth French) ; obligations, crédit, devises, matières premières. |
| Méthode (détecteur, stratégie, allocation) | Rendements en excès mis à l'échelle par cible / volatilité estimée avec les rendements jusqu'à t−2, estimateurs exponentiels de plusieurs demi-vies (la plus lente : 90 jours) ; cible 10 % par an ; une constante k ≈ 1 fixée ex post pour atteindre la cible sur tout l'échantillon. |
| Coûts inclus ? Lesquels ? | Oui : 1 pb pour les actions, 0,5 pb obligations et crédit, 1 à 3,5 pb matières premières ; Sharpe brut et net dans les tableaux. |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Non au sens strict : la constante k est fixée sur tout l'échantillon (biais relevé par Liu, Tang et Zhou 2019 et Bongaerts et al. 2020). |
| Délai d'exécution modélisé ? | Oui, un jour (volatilité jusqu'à t−2). |
| Nombre de variantes testées (déclaré ou estimé) | Plusieurs estimateurs et demi-vies, plus de 60 actifs. |
| Résultat principal (chiffré) | Le Sharpe monte pour les actifs risqués (actions, crédit) et pour les portefeuilles équilibrés et à parité de risque ; effet négligeable pour obligations, devises, matières premières. La volatilité de la volatilité et les queues gauches baissent partout ; drawdowns réduits pour les portefeuilles équilibrés. **Actions américaines, 1927–2017** : Sharpe de 0,40 à 0,48–0,51, pertes extrêmes mensuelles et kurtosis plus faibles, perte maximale plus faible (affirmé sans chiffre ; détail dans un supplément non lu). L'exposition moyenne est plus haute avec le ciblage. *(Complété le 24/12/2026.)* |
| Ce qui est reproductible chez moi | Oui (notre ciblage est proche, sans constante ex post). |
| Doutes, angles morts, signes de surapprentissage | Constante ex post ; auteurs d'une société de gestion ; coûts très bas (1 pb). |
| Ce que j'en retiens pour le projet | Explication par l'effet de levier : la volatilité monte quand les prix baissent, donc le ciblage introduit un peu de momentum. C'est l'hypothèse de DEC-03 (l'effet de levier prédit-il où le ciblage aide ?). |

**Verdict** : preuve solide pour la réduction des queues ; gain de Sharpe limité aux actifs risqués et légèrement surestimé par la constante ex post.
