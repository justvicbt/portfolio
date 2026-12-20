# Fiche de lecture — Dao, Nguyen, Deremble, Lempérière, Bouchaud & Potters (2016), protection de queue par la tendance

> **Accès au texte** : version HTML intégrale lue par un agent de lecture web ; je n'ai pas relu le texte moi-même : équations et figures citées d'après son rapport.

- **Référence complète** : Dao, T.-L., Nguyen, T.-T., Deremble, C., Lempérière, Y., Bouchaud, J.-P. & Potters, M. (2016). *Tail protection for long investors: trend convexity at work*. Prépublication arXiv 1607.02410.
- **Lien** : https://arxiv.org/abs/1607.02410
- **Lu le** : 20/12/2026 · **Pistes concernées** : NP-16 (deux vitesses), NP-19, DEC-01, NP-25

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | D'où vient la performance du suivi de tendance, et contre quels mouvements protège-t-il un investisseur long ? |
| Données et période | Futures S&P 500 (1983–2015) ; réplique de l'indice SG CTA sur futures liquides (2000–2015). |
| Méthode (détecteur, stratégie, allocation) | Calcul analytique : le gain d'une tendance sur T jours vaut, en espérance, l'écart entre la variance de long terme et la somme des variances quotidiennes (éq. 7–10) ; pour un filtre exponentiel, une forme quadratique en la tendance normalisée (éq. 13–14). |
| Coûts inclus ? Lesquels ? | Seulement pour la réplique CTA (coûts forfaitaires et frais) ; le modèle théorique est brut. |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Non (réplique calibrée sur les mêmes données ; horizon τ = 180 jours choisi par corrélation). |
| Délai d'exécution modélisé ? | Rééquilibrage modélisé : la protection disparaît pour les chocs plus rapides que la fréquence de rééquilibrage (§2.6). |
| Nombre de variantes testées (déclaré ou estimé) | Peu (un horizon choisi). |
| Résultat principal (chiffré) | Une tendance d'horizon τ ne protège que des mouvements de l'ordre de τ, pas des chocs de quelques jours ni des écarts d'ouverture (§2.2, §5). R² de la convexité faible (0,02 à 0,18). |
| Ce qui est reproductible chez moi | Oui : mesurer variance longue moins variance courte sur nos épisodes. |
| Doutes, angles morts, signes de surapprentissage | Hypothèses gaussiennes ; horizon choisi sur les données ; R² faible. |
| Ce que j'en retiens pour le projet | Fondement théorique de NP-16 : la tendance lente couvre les baisses lentes, que le ciblage couvre mal (conjecture d'E12) ; ni l'un ni l'autre ne couvre un krach de quelques jours si l'horizon est long. Le ratio de variances long/court est une variable candidate pour NP-25. |

**Verdict** : preuve solide sur le mécanisme théorique ; preuve faible empiriquement (R² bas).
