# Fiche de lecture — Kurth, Eisler, Rej & Bouchaud (2026), la tendance est-elle encore une amie ?

> **Accès au texte** : version HTML lue par un agent de lecture web jusqu'à la section 7 et la conclusion ; annexes seulement résumées. Je n'ai pas relu le texte moi-même : les chiffres ci-dessous viennent de son rapport (tableau 1, figures 2, 4, 10, 11).

- **Référence complète** : Kurth, Eisler, Rej & Bouchaud (2026). *Is Trend Still Your Friend?* Prépublication arXiv 2607.01550.
- **Lien** : https://arxiv.org/abs/2607.01550
- **Lu le** : 20/12/2026 · **Pistes concernées** : P18 (rétrogradée), NP-16 (deux vitesses), NP-11

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Le suivi de tendance systématique reste-t-il rentable, et pourquoi les tendances courtes ont-elles cessé de payer ? |
| Données et période | Environ 100 contrats à terme liquides (matières premières, indices actions, devises, obligations), quotidien, 1995–2025. |
| Méthode (détecteur, stratégie, allocation) | Signal EWMA rapide moins EWMA lente (horizons τ = 5, 10, 20, 50 jours), normalisé et borné, position = signal / volatilité. |
| Coûts inclus ? Lesquels ? | Pas de coûts explicites dans les courbes principales ; impact estimé à part (environ 0,1 de Sharpe à 1 % de participation). |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Comparaison de deux périodes (1995–2009, 2009–2025), pas un protocole préenregistré. |
| Délai d'exécution modélisé ? | Non précisé dans le rapport. |
| Nombre de variantes testées (déclaré ou estimé) | 4 horizons, 2 pondérations, découpages par taille de tick et par classe d'actifs ; pas de correction pour tests multiples. |
| Résultat principal (chiffré) | Sharpe 1995–2009 → 2009–2025 (tableau 1) : τ = 5 : 0,84 → 0,12 ; τ = 50 : 0,70 → 0,40. Les indices actions et les devises perdent presque tout sur les tendances rapides. Explication retenue : la taille de tick rapportée à la volatilité. |
| Ce qui est reproductible chez moi | Oui (tendances EWM sur nos indices). |
| Doutes, angles morts, signes de surapprentissage | Le texte dit les signaux lents « à peu près intacts » alors que τ = 50 perd 43 % de son Sharpe ; mécanisme interprétatif ; dates de rupture variables (2008 à 2011). |
| Ce que j'en retiens pour le projet | Confirme la rétrogradation de P18 (tendance courte). Pour NP-16, une tendance lente de 200 jours est plus défendable qu'une courte, mais elle s'est aussi affaiblie. |

**Verdict** : preuve solide sur la disparition des tendances rapides ; preuve plus faible pour le mécanisme.
