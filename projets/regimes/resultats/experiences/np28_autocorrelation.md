# NP-28 — Pré-test d'autocorrélation (condition de Kaminski et Lo), entraînement 1990–2007

*21/12/2026 · `python -m experiences.np28_autocorrelation` · données : `np28_autocorrelation.csv`, `np28_tendance.csv` · tests : `tests/test_np28_autocorrelation.py` · **exploratoire, 0 essai, aucune donnée de test lue**.*

## Ce qui est mesuré
Pour chacun des 8 marchés, sur 1990–2007 seulement, aux horizons de 20, 60, 120 et 250 jours :
- le **ratio de variance** de Lo et MacKinlay (rendements log chevauchants), avec sa statistique z* robuste à l'hétéroscédasticité ;
- l'**autocorrélation d'ordre 1 ρ** des rendements non chevauchants sur h jours (IC ±1,96/√n), comparée au **Sharpe à la même fréquence**.

**Règle lue dans Kaminski et Lo** (version SSRN 2007, proposition 2, éq. 16 à 18, relue le 21/12/2026). Pour des rendements AR(1), une règle d'arrêt vérifie Δμ/p_o ≥ −π + ρσ (Δμ : gain de rendement espéré ; p_o : part du temps passée hors marché ; π : prime de risque) :
- **ρ ≤ 0** : la règle coûte du rendement espéré au premier ordre (Δμ ≈ −p_o·π, comme sous marche aléatoire) ;
- **ρ ≥ π/σ** (le Sharpe à la fréquence de ρ) : condition **suffisante** pour un gain ;
- **entre les deux** : la proposition ne donne pas le signe.

*Correction* : ma fiche du 20/12 écrivait « ne paie que si ρσ > π ». C'est faux, la condition est suffisante, pas nécessaire. La fiche et le rapport NP-35 sont corrigés.

## Résultats

| Horizon | ρ moyen | Sharpe moyen à cet horizon | Ratios de variance significatifs | ρ significativement > 0 | Condition suffisante exclue par l'IC |
|---|---|---|---|---|---|
| 20 j | −0,01 | 0,14 | 0 / 8 | 0 / 8 | **5** / 8 |
| 60 j | −0,00 | 0,24 | 0 / 8 | 0 / 8 | **5** / 8 |
| 120 j | +0,14 | 0,35 | 0 / 8 | 0 / 8 | 2 / 8 |
| 250 j | +0,11 | 0,48 | 0 / 8 | 0 / 8 | 3 / 8 |

Moyennes sur des marchés liés, à titre indicatif ; le détail par marché est dans le CSV.

- **Aucune trace de momentum ni de retour à la moyenne sur l'entraînement** : aucun ratio de variance n'a |z*| > 1,96 et aucune autocorrélation n'a un IC qui exclut zéro. Le Nasdaq-100, le S&P 500 et le FTSE ont des ratios inférieurs à 1 à 20 et 60 jours (z* de −1,4 à −1,8), sans être significatifs.
- **Aux horizons courts (20 et 60 jours)**, ρ vaut zéro à ±0,07 près, et sur 5 marchés l'IC exclut ρ ≥ Sharpe. La condition suffisante de Kaminski et Lo est donc rejetée.
- **Aux horizons longs (120 et 250 jours)**, ρ est positif en moyenne (+0,11 à +0,14) mais reste sous le Sharpe partout. Avec seulement 17 à 37 rendements non chevauchants, l'IC fait ±0,3 à ±0,5 : **l'entraînement ne peut pas trancher**.
- **Nikkei** : la prime de 1990–2007 est négative (−2,6 % par an). Kaminski et Lo prédisent alors un *gain* de toute règle d'arrêt (Δμ = −p_o·π > 0). C'est un effet de l'échantillon (la baisse japonaise après 1990) : ses lectures sont marquées « sans portée ».

## Prédictions écrites d'avance (avant tout protocole)

Elles portent sur le **rendement espéré**, que Kaminski et Lo traitent. Elles ne portent **pas** sur la CDaR, qu'une exposition plus faible peut réduire même quand le rendement baisse.

| Expérience | Règle et horizon | Prédiction sur le rendement espéré | Ce que cela laisse ouvert |
|---|---|---|---|
| **E17** (H52, frein de drawdown) | sortie après une perte cumulée, horizon de 20 à 60 jours | **coût**, environ p_o·π, sans rebond rattrapé (ρ ≈ 0 ; condition suffisante exclue sur 5 marchés) | une baisse de CDaR par la seule réduction d'exposition ; le critère « rendement après les creux perdu » de H52 devrait être atteint |
| **E20** (H55 v2, tendance de 200 jours) | exposition 0,3 sous la moyenne exponentielle de 200 jours, horizon de 120 à 250 jours | **coût par défaut** sous marche aléatoire : p_o·(1 − 0,3)·π ≈ **1,4 à 3,1 % par an** selon le marché (p_o de 22 à 30 %, `np28_tendance.csv`) ; un momentum à 120–250 jours pourrait le compenser, mais l'entraînement ne le montre pas | le gain de CDaR de +11 à +16 pt estimé dans NP-35 serait payé en rendement espéré, sauf momentum non démontré |
| **E22** (H58 v2 Wang-Yan, H59 v2 Bongaerts) | réduction d'exposition sur la volatilité, sans seuil de perte | Kaminski et Lo **ne s'appliquent pas directement** ; la volatilité baissière réagit aux pertes de 20 à 60 jours, où ρ ≈ 0. Un gain de rendement ne pourrait venir que du timing de la volatilité, pas du momentum | rien de tranché ici |

## Limites
- **Formule du ratio de variance** : elle n'a pas été relue dans Lo et MacKinlay (1988) pendant la session. Elle est contrôlée par simulation : taille de 5 % sous marche aléatoire, robustesse à une volatilité par paliers, valeur théorique sous AR(1), et test du test (AR(1) à ±0,2 détecté).
- **Proposition 2** : c'est une approximation au premier ordre pour un AR(1) avec des « paramètres raisonnables » ; nos règles ne sont pas exactement la règle 0/1 de Kaminski et Lo (exposition 0,3 au lieu de 0, réentrée sur la tendance plutôt que sur un rendement mensuel).
- **Échantillon** : un seul, 18 ans, dominé par la bulle et le krach de 2000 ; ρ à 120 et 250 jours repose sur 17 à 37 observations.
- **Prime π** : elle est mesurée avec un cash à 0 %, comme les backtests. Avec un cash rémunéré (E13), π et le coût prédit seraient plus faibles.
