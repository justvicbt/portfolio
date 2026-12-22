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

## Second candidat : rebonds liés à la volatilité (après E40), trop faible

*21/12/2026 · paramètre estimé sur l'entraînement 1990–2007 seulement ; modèle jouet ; aucun épisode de 2008–2026 relu.*

**Mécanisme** (suggéré par E40 : 61 % des hausses réalisées en exposition basse) : la perte de la stratégie vaut à peu près w̄·L + T·cov(w_t, r_t). Si r_t ≈ a + b·σ̂_{t−2}, alors cov(w, r) = b·cov(w, σ̂), calculable sur le chemin de volatilité de la formule.

**Estimation de b** (règle fixée avant le calcul : pente à l'intérieur des épisodes baissiers de l'entraînement) :
- dans les épisodes : **b = 0,0027** par unité de volatilité annualisée (erreur type robuste 0,0024 ; t = 1,1 ; 8 928 jours) ;
- tous les jours (secondaire) : b = 0,0016 (t = 1,2).

Le signe est celui du mécanisme, mais la pente n'est pas significative.

**Taille de la correction** (modèle jouet) : de **+0,001 à +0,006** de part évitée selon l'épisode (σ0 de 0,12 à 0,18, σ1 de 0,25 à 0,60, T de 40 à 300 jours), contre une erreur de timing de 0,145 dans E40.

**Résultat : insuffisant.** Le modèle jouet n'a qu'un saut de volatilité au début de l'épisode, que l'estimateur rattrape en une trentaine de jours. Le coût de timing réel vient sans doute de pics répétés à l'intérieur des épisodes, avec des rebonds qui tombent dans ces pics. Une pente linéaire estimée sur l'entraînement ne le capte pas.

## Décision et loi v2 figée (21/12/2026)
Décision de Victor : la v2 garde le classement de la v1 (corrélation de rang 0,72 dans E28) et corrige seulement son niveau.
- **v2 = v1 − δ**, δ = **0,1121** : erreur moyenne (prédite − réalisée) de la v1 sur les **33 épisodes de l'entraînement** (pics de 1990–2007, perte du buy & hold d'au moins 10 %, 8 marchés ; médiane 0,101, écart-type 0,094). Ces données sont autorisées pour fixer un paramètre.
  - **Erratum du 22/12/2026 (FAI-47)** : ce n'est pas exact pour 7 de ces 33 épisodes. Leur pic est en 2007, mais leur creux est au 28/02/2009 : ce sont ceux de la crise de 2008, et leurs rendements sont surtout en période de test. Sans eux, δ vaudrait 0,1006 (revue n°5 ; recalculé et confirmé dans [E46](../docs/protocoles/E46_timing_vitesse.md)). **δ reste figé à 0,1121** ; 0,1006 sert de sensibilité. La réserve n'est pas touchée.
- Figée dans `outils/protection.py` (`part_evitee_predite_v2`, `DELTA_V2`).
- **Évaluée une seule fois, sur la réserve** (préenregistrement final), contre la même constante qu'E28 (part réalisée moyenne des épisodes de l'entraînement). **Jamais sur 2008–2026.**
- **Limite connue d'avance** : le biais observé dans E28 sur 2008–2026 (0,23) est le double de δ (0,11). Le niveau des épisodes de la réserve peut différer encore ; la v2 ne corrige qu'un biais moyen d'entraînement.
