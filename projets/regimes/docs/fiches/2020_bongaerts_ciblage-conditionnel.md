# Fiche de lecture — Bongaerts, Kang & van Dijk (2020), ciblage de volatilité conditionnel

> **Accès au texte** : texte intégral (accès libre), extrait localement ; lus : introduction, données et méthode (éq. 2–3), coûts, tableaux 1, 3 et 4, conclusion.

- **Référence complète** : Bongaerts, D., Kang, X. & van Dijk, M. (2020). *Conditional Volatility Targeting*. Financial Analysts Journal 76(4), 54–71 (accès libre, CC BY-NC-ND).
- **Lien** : https://doi.org/10.1080/0015198X.2020.1790853 (PDF : repub.eur.nl/pub/130215)
- **Lu le** : 20/12/2026 · **Pistes concernées** : NP-27 (variante Bongaerts, H59 v2), P16 (déjà publiée), FAI-21

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Le ciblage de volatilité classique améliore-t-il les marchés actions mondiaux, et un ciblage limité aux états extrêmes fait-il mieux ? |
| Données et période | 10 marchés (futures sur indices : États-Unis, Japon, Royaume-Uni, France, Canada, Allemagne, Suisse, Australie, Pays-Bas, Hong Kong), données quotidiennes 1972–2019, stratégies 1982–2019 ; facteurs actions investissables. |
| Méthode (détecteur, stratégie, allocation) | Classique : rééquilibrage mensuel, exposition = cible / volatilité réalisée du mois précédent (sans le dernier jour), cible = volatilité réalisée de long terme jusqu'au mois t−1. Conditionnel : volatilités mensuelles passées classées en quintiles (jusqu'à t−1) ; quintile haut → on réduit, quintile bas → on augmente jusqu'à un levier maximal, sinon exposition 1 (éq. 3). Une version sans levier (seulement les états hauts) est en annexe (tableau A2). |
| Coûts inclus ? Lesquels ? | Oui : 3 pb sur les futures (5 pb avant les 20 dernières années) ; tous les résultats sont nets. |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Oui : quintiles et cible calculés seulement sur le passé. Ils reproduisent le biais de constante ex post de Moreira-Muir et Harvey et l'évitent. |
| Délai d'exécution modélisé ? | Volatilité connue un jour avant le rééquilibrage. |
| Nombre de variantes testées (déclaré ou estimé) | 2 stratégies, variantes de bandes (tableau 4), plusieurs méthodes d'états en robustesse. |
| Résultat principal (chiffré) | Classique (tableau 1) : Sharpe significativement amélioré seulement aux États-Unis (+0,15) ; drawdown aggravé au Royaume-Uni (+9,8 points) et au Canada (+4,0) ; rotation de 1,8 à 2,4 fois par an. Conditionnel (tableau 3) : drawdown réduit sur la plupart des marchés (par exemple −8,3 points aux États-Unis, −10,4 en Allemagne), Sharpe +0,16 aux États-Unis, rotation de 0,9 à 1,6. |
| Ce qui est reproductible chez moi | Oui : notre ciblage plafonné à 1 correspond à leur version sans levier ; les quintiles d'une volatilité glissante passée sont faciles à calculer en quotidien. |
| Doutes, angles morts, signes de surapprentissage | Mensuel ; levier dans les états calmes (non applicable chez nous) ; gains modestes et significatifs surtout aux États-Unis. |
| Ce que j'en retiens pour le projet | C'est la version publiée de notre piste P16 et la variante à reprendre dans E22 (NP-27) : paramètres des quintiles et rééquilibrage mensuel à reprendre tels quels, version sans levier. Leur constat « le ciblage classique peut aggraver les drawdowns » rejoint E12 (Hang Seng). |

**Verdict** : preuve solide et directement utilisable (paramètres publiés, coûts, temps réel) ; gains modestes.
