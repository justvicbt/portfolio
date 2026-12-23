# Fiche de lecture — Rickenberg (2019), cibler la VaR et la CVaR

> **Accès au texte** : texte intégral (PDF libre de la GARP), extrait localement ; lus : résumé, évaluation (tableaux V à VIII et leur commentaire). Le reste parcouru.

- **Référence complète** : Rickenberg, L. (2019). *Tail Risk Targeting: Target VaR and CVaR Strategies*. Document de travail, SSRN 3444999 (29 août 2019).
- **Lien** : https://www.garp.org/hubfs/Whitepapers/a2r1W0000015Rx0QAE_Whitepaper.TailRisk.Oct19.pdf
- **Lu le** : 23/12/2026 · **Pistes concernées** : NP-61 (H86), P2

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Cibler la VaR ou la CVaR fait-il mieux que cibler la volatilité ? |
| Données et période | **Marché américain de Kenneth French, novembre 1929 à 2018 (annexe D.4)** ; DAX et portefeuille 60/40, quotidien, 2000–2018 ; sous-périodes 15/07/2008–15/07/2009 (crise) et 16/07/2009–15/07/2011 (reprise). |
| Méthode (détecteur, stratégie, allocation) | Exposition = cible / risque prévu (historique, EWMA, GARCH) ; variante qui change de mesure selon le régime. |
| Coûts inclus ? Lesquels ? | **Non** dans l'évaluation principale (dit avant le tableau V) ; la littérature est citée pour dire que l'effet est faible. |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Prévisions à un jour, en ligne ; choix du découpage 2008–2009 après coup. |
| Délai d'exécution modélisé ? | Rééquilibrage quotidien ; délai non relevé. |
| Nombre de variantes testées (déclaré ou estimé) | Une quinzaine de modèles. |
| Résultat principal (chiffré) | Tableau VII : pendant la crise, ciblage EWMA −3,4 % contre −18,4 % pour le DAX ; pendant la reprise, le DAX fait mieux. Valeur économique du ciblage de volatilité : positive en crise, négative en reprise (tableau VIII). |
| Ce qui est reproductible chez moi | Oui (EWMA, DAX). |
| Doutes, angles morts, signes de surapprentissage | Un seul marché, une seule crise, comparaison au buy & hold : le gain mêle exposition plus basse et timing. |
| Ce que j'en retiens pour le projet | Montre le même partage « crise contre reprise », **entre** phases. H86 porte sur l'**intérieur** des baisses, à exposition moyenne égale. À citer pour situer la différence. |

**Verdict** : preuve faible pour notre question (une crise, sans contrôle de l'exposition), utile comme point de comparaison.
