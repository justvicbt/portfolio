# Fiche de lecture — Pagan & Sossounov (2003), un cadre simple pour les marchés haussiers et baissiers

> **Accès au texte** : **texte intégral** (version publiée, PDF fourni par Victor le 21/12/2026), extrait localement et lu en entier (sections 1 à 7, annexes A et B, tableaux I à VI).

- **Référence complète** : Pagan, A. R. & Sossounov, K. A. (2003). *A simple framework for analysing bull and bear markets*. Journal of Applied Econometrics 18(1), 23–46.
- **Lien** : https://doi.org/10.1002/jae.664
- **Lu le** : 20/12/2026 (résumé), **21/12/2026 (texte intégral)** · **Pistes concernées** : NP-26 (datation des épisodes, H57 v2), NP-41 (H57 v3), NP-35, FAI-21

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | Comment dater les marchés haussiers et baissiers, et quels modèles de rendements (statistiques ou économiques) en reproduisent les caractéristiques (durée, amplitude, forme) ? |
| Données et période | États-Unis, prix **mensuels** équivalents au S&P 500, 1835/1–1997/5 (Schwert 1990 jusqu'en 1870, puis S&P ; trou de 1914 interpolé). Gains en capital, pas rendements totaux. |
| Méthode (détecteur, stratégie, allocation) | Bry-Boschan adapté (annexe B), **sans lissage** : (1) pics et creux candidats = maximum ou minimum d'une fenêtre de **8 mois** de chaque côté ; alternance imposée (le plus haut de plusieurs pics, le plus bas de plusieurs creux) ; (2) censures, en rétablissant l'alternance après chacune : pas de tournant à moins de **6 mois** des bords ; extrémités qui ne sont pas des extrêmes retirées ; cycles de moins de **16 mois** retirés ; phases de moins de **4 mois** retirées, **sauf variation de plus de 20 %**. |
| Coûts inclus ? Lesquels ? | Sans objet (datation, pas de stratégie). |
| Test hors échantillon ? Inférence en ligne ou lissée ? | **Datation ex post** (fenêtre centrée de 8 mois) : elle sert à décrire le passé, jamais à décider en ligne. |
| Délai d'exécution modélisé ? | Sans objet. |
| Nombre de variantes testées (déclaré ou estimé) | Paramètres choisis par raisonnement (théorie de Dow, datation des cycles économiques) et non par optimisation ; une seule version de l'algorithme. Modèles comparés : marche aléatoire avec et sans dérive, GARCH, EGARCH, Markov à durée (DDMS-DD), Gordon-St Amour, Campbell-Cochrane. |
| Résultat principal (chiffré) | Tableau I (1889–1997) : baisses de **14 mois** en moyenne, hausses de **25 mois** ; amplitude −31 % et +45 % (log). Tableau IV : une **marche aléatoire avec dérive** (μ = 0,0039, σ = 0,0448 par mois) reproduit ces chiffres aussi bien que GARCH, EGARCH ou le Markov à durée ; seule la **forme** des phases (indice « excess ») lui échappe, mieux approchée par l'EGARCH (effet de levier). Tableau II : dates d'après-guerre (par exemple 1987/8 → 1987/11, 1990/5 → 1990/10, 1994/1 → 1994/6). |
| Ce qui est reproductible chez moi | L'algorithme (annexe B) sur des prix de fin de mois, avec le tableau II comme contrôle sur le S&P 500 de 1985 à 1997 (avant notre test). |
| Doutes, angles morts, signes de surapprentissage | **Règle des 20 % ambiguë** : la section 2 parle d'une chute de 20 % « en un seul mois », l'annexe B d'une variation de la phase de plus de 20 % ; le choix doit être déclaré. La règle « extrémités » (2b) est elliptique dans l'annexe. Erreurs types asymptotiques peu fiables (les auteurs le disent) ; d'où leurs simulations. |
| Ce que j'en retiens pour le projet | C'est la datation publiée à utiliser pour NP-26 (E21) au lieu de seuils maison, sur des prix **mensuels**. Leur résultat fixe le nul : si une marche aléatoire produit déjà les marchés baissiers, une relation « choc de volatilité × part évitée » doit battre des marchés simulés sans prévisibilité ; comme seul l'EGARCH capte la forme des phases, le nul asymétrique (GJR, H57 v3) est le plus exigeant. |

**Verdict** : preuve solide pour l'algorithme et le résultat « marche aléatoire » (simulations à 10 000 répétitions, tableaux publiés) ; algorithme directement reproductible, avec une ambiguïté à trancher sur la règle des 20 %.
