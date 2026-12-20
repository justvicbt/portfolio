# Fiche de lecture — Gençay (2026), ce qui survit à une évaluation honnête

> **Accès au texte** : version HTML intégrale lue par un agent de lecture web ; je n'ai pas relu le texte moi-même : sections et tableaux cités d'après son rapport.

- **Référence complète** : Gençay (2026). *What survives honest evaluation?* Prépublication arXiv 2608.27734.
- **Lien** : https://arxiv.org/abs/2608.27734
- **Lu le** : 20/12/2026 · **Pistes concernées** : FAI-09, NP-10, FAI-20 (budget d'essais), F4

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Que reste-t-il des stratégies découvertes par des agents LLM une fois la fuite et l'intensité de recherche corrigées structurellement ? |
| Données et période | 453 actions américaines en point-in-time (2015–2026) ; 39 ETF multi-actifs (2007–2025). |
| Méthode (détecteur, stratégie, allocation) | Un agent compose des stratégies avec des outils validés ; registre de toutes les évaluations ; DSR indexé au nombre d'essais enregistrés ; PBO par CSCV (16 blocs). |
| Coûts inclus ? Lesquels ? | Oui : 1 pb de commission, 2 pb d'écart, impact en racine carrée, coût d'emprunt ; stress ×0,5 et ×2 (tableau 5). |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Oui : fenêtre de conception, puis évaluation gelée. |
| Délai d'exécution modélisé ? | Non précisé dans le rapport. |
| Nombre de variantes testées (déclaré ou estimé) | Environ 20 candidats par expérience ; tous enregistrés. |
| Résultat principal (chiffré) | Une fuite volontaire (rendement du lendemain) obtient un DSR de 1,00 (tableau 2) : la correction statistique ne voit pas la fuite. Aucune stratégie trouvée par LLM n'est certifiée ; un Sharpe vrai de 0,6 demande environ 11 ans pour t ≈ 2 (§7). |
| Ce qui est reproductible chez moi | Le registre de toutes les exécutions (NP-10) et le budget d'essais sont applicables tels quels. |
| Doutes, angles morts, signes de surapprentissage | Un seul auteur ; deux modèles de langage ; PBO grossier sur 20 candidats ; seuil de certification choisi par l'auteur. |
| Ce que j'en retiens pour le projet | Justifie nos garde-fous structurels (outil E08, verrou des protocoles, budget de 200 essais) et le constat d'E11 : un forward court ne mesure pas l'avantage. |

**Verdict** : preuve solide sur la méthode (contre-exemple de la fuite) ; preuve faible sur l'ampleur générale.
