# Fiche de lecture — Kaminski & Lo (2014), quand les règles d'arrêt arrêtent-elles les pertes ?

> **Accès au texte** : texte intégral de la **version de travail SSRN du 3 janvier 2007** (ssrn.com/abstract=968338, fournie par Victor le 20/12/2026), extrait localement ; lus : résumé, introduction, définition 1 (règle, éq. 2–3), propositions 1 à 3, figure 1, conclusion (§6). La version publiée (2014) peut différer : numéros d'équations et chiffres à recouper avant de citer le papier.

- **Référence complète** : Kaminski, K. M. & Lo, A. W. (2014). *When do stop-loss rules stop losses?* Journal of Financial Markets 18, 234–254. Version de travail : SSRN 968338 (2007).
- **Lien** : https://doi.org/10.1016/j.finmar.2013.07.001 · https://ssrn.com/abstract=968338
- **Lu le** : 20/12/2026 · **Pistes concernées** : NP-28 (pré-test d'autocorrélation), NP-03 (frein, H52), NP-16 (tendance), NP-25

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Quand une règle d'arrêt des pertes (sortir vers un actif sans risque après une perte cumulée) augmente-t-elle le rendement espéré d'une stratégie ? |
| Données et période | Actions américaines contre obligations d'État américaines de long terme (l'actif de repli), rendements **mensuels** de janvier 1950 à décembre 2004 ; de janvier 1926 à décembre 2004 au §5.4 (modèle à régimes). *(Période complétée le 24/12/2026.)* |
| Méthode (détecteur, stratégie, allocation) | Règle 0/1 (définition 1, éq. 2) : sortir si le rendement cumulé sur J périodes passe sous −γ ; rentrer dès qu'un rendement mensuel dépasse δ. Mesures : « prime d'arrêt » Δμ (gain de rendement espéré), Δμ / p_o (gain par période passée hors marché, p_o = probabilité d'être sorti), variation de variance et de Sharpe. |
| Coûts inclus ? Lesquels ? | Aucun coût de transaction trouvé dans la version de travail. |
| Test hors échantillon ? Inférence en ligne ou lissée ? | La règle n'utilise que le passé ; mais la grille de paramètres est évaluée sur tout l'échantillon, sans test hors échantillon séparé. |
| Délai d'exécution modélisé ? | Décision sur le rendement du mois t−1 pour la position du mois t. |
| Nombre de variantes testées (déclaré ou estimé) | Grille : γ de 4 à 14 %, J = 3, 6, 12, 18 mois, δ = 0 (figure 1), soit plusieurs dizaines de couples. |
| Résultat principal (chiffré) | **Proposition 1** : sous marche aléatoire, Δμ = −p_o × π (π = prime de risque) : la règle coûte toujours du rendement. **Proposition 2** (AR(1) de coefficient ρ, éq. 16 à 18) : Δμ / p_o = −π + ρσ + η, avec η ≥ 0 pour ρ > 0, donc Δμ / p_o ≥ −π + ρσ. Une règle peut payer si ρ ≥ π/σ, le Sharpe mesuré à la fréquence de ρ : condition **suffisante**, pas nécessaire (correction du 21/12/2026 : la fiche écrivait « seulement si »). Pour ρ < 0, la règle coûte du rendement au premier ordre. **Proposition 3** : avec des régimes markoviens, gain si la règle sort au bon moment avec assez de précision (69,9 % dans leur calibration). Empiriquement : certaines règles ajoutent 50 à 100 pb par mois pendant les périodes de sortie, avec une forte baisse de variance. |
| Ce qui est reproductible chez moi | La condition de la proposition 2 : estimer ρ (autocorrélation à l'horizon de la règle) et le Sharpe à la même fréquence sur l'entraînement, et les comparer avant de tester toute règle d'arrêt, de réentrée ou de tendance (fait : [NP-28](../../resultats/experiences/np28_autocorrelation.md)). |
| Doutes, angles morts, signes de surapprentissage | Mensuel, un seul marché, pas de coûts, grille évaluée sur tout l'échantillon (pas de correction pour essais multiples) ; le gain empirique dépend de l'épisode de « fuite vers la qualité ». |
| Ce que j'en retiens pour le projet | C'est la règle appliquée dans NP-28 : avec ρ ≤ 0, prédire d'avance qu'un frein (E17) ou une tendance (E20) coûtera du rendement espéré ; avec 0 < ρ < Sharpe, la proposition ne donne pas le signe ; avec ρ ≥ Sharpe, un gain est possible. Une règle d'arrêt n'est pas une assurance gratuite. |

**Verdict** : preuve solide pour le résultat analytique (propositions 1 et 2) ; preuve faible pour le gain empirique (mensuel, sans coûts, grille non corrigée).
