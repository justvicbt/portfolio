---
name: preregistrer
description: Prépare le protocole préenregistré d'une expérience (hypothèse, données, méthode, variantes, métrique principale, critère de décision) avant tout lancement sur données de test. À utiliser quand Victor veut tester une piste ou une hypothèse, ou avant d'écrire le code d'une nouvelle expérience.
argument-hint: "<numéro de piste (P..) ou d'hypothèse (H..)>"
---

# Préenregistrer une expérience

1. Lis la piste ou l'hypothèse dans `docs/pistes.md` et `docs/hypotheses.md`. S'il existe déjà un brouillon dans `docs/protocoles/`, complète-le au lieu d'en créer un autre.
2. Copie `docs/protocoles/_modele.md` vers `docs/protocoles/EXX_nom.md` (numéro suivant).
3. Exige des réponses précises, et pose la question à Victor si l'une manque :
   - **une seule** métrique principale ;
   - la liste **exacte** des variantes évaluées sur le test (elles iront au journal des essais) ;
   - d'où viennent les paramètres : fixés à l'avance, ou choisis sur une validation distincte du test ;
   - le critère « réfutée / non réfutée / non concluant », chiffré.
4. Vérifie la cohérence avec les règles de `CLAUDE.md` : pas d'anticipation, coûts inclus, écarts appariés avec IC.
5. Ne lance **rien** sur les données de test dans cette skill. Termine en rappelant que le protocole doit être commité (par Victor) avant le lancement.
