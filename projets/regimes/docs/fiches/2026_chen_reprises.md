# Fiche de lecture — Chen (2026), contractions multiplicatives, reprises additives

> **Accès au texte** : lu en partie par un agent de lecture web (résumé, introduction, §3.1, annexes B.4 à F) ; les sections 3.2 à 5.5 n'ont été vues qu'en résumé. Je n'ai pas relu le texte moi-même.

- **Référence complète** : Chen (2026). *Multiplicative contractions, additive recoveries*. Prépublication arXiv 2604.23315.
- **Lien** : https://arxiv.org/abs/2604.23315
- **Lu le** : 20/12/2026 · **Pistes concernées** : FAI-15 (unité = épisode), FAI-16, NP-23, NP-26, DEC-01

| Rubrique | Réponse (une à trois lignes) |
|---|---|
| Hypothèse / question | La dynamique de l'exposition au risque est-elle multiplicative en baisse et additive en reprise, et la durée de reprise croît-elle avec la profondeur ? |
| Données et période | S&P 500 depuis 1950 et 8 autres indices (dont FTSE 100, DAX, Nikkei 225, Hang Seng, CAC 40), quotidien ; marge FINRA mensuelle (1997–2026). |
| Méthode (détecteur, stratégie, allocation) | Épisodes : baisse d'au moins 5 % depuis un plus haut historique ; durée pic → creux et creux → retour au pic ; classes de profondeur. |
| Coûts inclus ? Lesquels ? | Sans objet (pas de stratégie). |
| Test hors échantillon ? Inférence en ligne ou lissée ? | Sans objet ; modèles nuls par bootstrap stationnaire à blocs de 63 jours (§5.5, vu en résumé). |
| Délai d'exécution modélisé ? | Sans objet. |
| Nombre de variantes testées (déclaré ou estimé) | Plusieurs seuils (3, 5, 10 %) et modèles nuls. |
| Résultat principal (chiffré) | 73 épisodes de 5 % ou plus sur le S&P 500 depuis 1950. Pour les baisses de plus de 30 % : 362 jours médians de baisse, 1 123 de reprise, soit 3,1 fois plus. Schéma vu sur 8 indices sur 9 ; le Nikkei (pic de 1989 jamais retrouvé) est censuré. |
| Ce qui est reproductible chez moi | Oui : la datation et le décompte d'épisodes sur nos 8 marchés. |
| Doutes, angles morts, signes de surapprentissage | Partie centrale non relue ; marge FINRA comme proxy bruité ; peu d'épisodes dans les classes extrêmes ; incohérences de version relevées par l'agent. |
| Ce que j'en retiens pour le projet | Prendre l'épisode comme unité augmente le nombre d'observations (FAI-15) ; les reprises lentes après les grandes baisses justifient de mesurer la « taxe de reprise » du ciblage (DEC-01) et de l'inclure dans les scénarios de NP-23. |

**Verdict** : preuve solide sur les faits stylisés (nombreux indices, longue période) ; partie modèle non vérifiée.
