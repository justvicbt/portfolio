# NP-43 — Premier mécanisme candidat pour le biais de la loi de protection : réfuté sur simulé

*21/12/2026 · simulation seulement (aucun épisode observé lu) · formule figée `outils/protection.py` (version composée, `a2f46f5`).*

**Constat de départ (E28)** : sur les vrais épisodes de 2008–2026, la formule surestime la protection de 0,23 en moyenne. Dans les mondes GARCH et GJR, le biais n'est que de 0,01 à 0,04.

**Candidat testé, écrit avant le calcul** : l'inégalité de Jensen à l'intérieur de l'épisode. La formule utilise σ1, la volatilité moyenne quadratique, que dominent les pics ; l'exposition min(1, σ*/σ̂) est convexe en σ̂. Si la volatilité alterne entre accalmies et pics, l'exposition moyenne réelle serait plus haute que celle de la formule, et la protection plus faible. **Prédiction** : le biais croît avec la volatilité de la volatilité.

**Test** : volatilité stochastique, ln σ_t = ln 0,15 + 0,99 (ln σ_{t−1} − ln 0,15) + η ε_t ; 40 histoires de 9 000 jours par valeur de η ; épisodes datés par Pagan-Sossounov ; seuls les épisodes où le buy & hold perd au moins 10 %.

| η | Épisodes | Biais moyen (prédite − réalisée) | Biais médian |
|---|---|---|---|
| 0,03 | 347 | +0,022 | +0,023 |
| 0,06 | 335 | −0,002 | −0,005 |
| 0,10 | 335 | −0,047 | −0,030 |
| 0,15 | 351 | −0,048 | −0,035 |

**Résultat : candidat réfuté.** Plus la volatilité de la volatilité est forte, plus la formule *sous-estime* la protection. Ni Jensen, ni GARCH, ni GJR ne produisent le biais de +0,23.

**Candidats restants** (non testés) :
- rebonds concentrés dans les jours de forte volatilité, quand l'exposition est basse (timing défavorable à l'intérieur de l'épisode) ;
- retour à la moyenne quotidien en crise ;
- forme des baisses lentes : remontées d'exposition avant de nouvelles pertes.

Construire un monde simulé qui reproduise justement +0,23 reviendrait à régler la loi sur un résultat déjà vu.
