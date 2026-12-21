# E39 — Scénarios transplantés pour la stratégie du forward E11 (outil de risque)

*Protocole préenregistré : ce fichier est rempli et commité **avant** de lancer le rejeu. Après le lancement, on n'y change plus que la section « Résultat » et « Écarts au protocole ».*

- **Date du préenregistrement** : 21/12/2026. Origine : dossier complet v2, NP-23 (fiche de risque P30), tâche 8. **Statut : validé par Victor le 21/12/2026, avant tout lancement** (protocole commité tel quel en `7ce3e82`, seule cette ligne a changé).
- **Hypothèse** : aucune. C'est un outil de contrôle des risques, sans performance revendiquée. Le rejeu utilise des rendements de la période de test, d'où ce protocole, conformément à la règle « aucune exécution sur les données de test sans protocole validé, y compris un simple recalcul ».
- **Livrable** : la section « Scénarios » de [`docs/fiche_risque_modele.md`](../fiche_risque_modele.md).

## Question
Que ferait la stratégie qui tourne en direct (E11 : ciblage de volatilité sur le S&P 500, σ* = 12,68 %, position à t + 2, 10 pb, arrêt de sécurité à −9 % de drawdown) si l'un des pires épisodes connus, lents ou rapides, recommençait demain ?

## Scénarios (plages fixées ici)

| Scénario | Marché | Plage | Type |
|---|---|---|---|
| Nikkei 1990–1992 | Nikkei 225 | 01/01/1990 → 31/12/1992 | baisse lente |
| Nikkei 2000–2003 | Nikkei 225 | 01/01/2000 → 31/12/2003 | baisse lente |
| S&P 500 2008–2009 | S&P 500 | 01/01/2008 → 31/12/2009 | krach et reprise |
| FTSE 2008–2012 | FTSE 100 | 01/01/2008 → 31/12/2012 | krach puis lenteur |
| S&P 500 2020 | S&P 500 | 01/01/2020 → 31/12/2020 | krach rapide |
| Hang Seng 2018–2024 | Hang Seng | 01/01/2018 → 31/12/2024 | baisse lente |

Ce sont les épisodes nommés par le dossier (NP-23). La plage entière est rejouée, reprise comprise, pour mesurer aussi la durée sous l'eau.

## Méthode (fixée ici)
- **Remise à l'échelle** : chaque rendement du scénario est multiplié par la volatilité EWM actuelle du S&P 500 (dernière clôture du dernier téléchargement d'E11), divisée par la volatilité du marché du scénario sur les 250 séances avant la plage. La forme de l'épisode (choc relatif, durée) est gardée ; son niveau est ramené à aujourd'hui. Les rendements sont bornés à −95 %.
- **Rejeu** : le chemin est ajouté à la suite des clôtures réelles, sur des dates ouvrées fictives. La stratégie d'E11 (fonctions `poids_forward` et `portefeuille`, importées sans modification) est investie depuis son démarrage, le 18/12/2026.
- **Sorties par scénario** :
  - perte maximale de la stratégie et du buy & hold ;
  - pire semaine (5 séances) ;
  - plus longue durée sous l'eau (séances) ;
  - position moyenne ;
  - **séance où l'arrêt de sécurité de −9 % se déclencherait** (ou aucune).

## Variantes et nombre d'essais
**0 essai** : aucune stratégie n'est choisie ni comparée pour être retenue ; la stratégie est celle d'E11, figée. Tests : 0.

## Critère de décision
Sans objet (outil). Les sorties alimentent la fiche de risque. Elles servent à préparer les décisions D3/D5 (argent réel), qui restent à Victor.

## Prédiction
L'arrêt se déclenche dans les krachs rapides (2008, 2020) au bout de quelques semaines, après une perte proche de −9 %. Dans les baisses lentes (Hang Seng, Nikkei), la stratégie reste longtemps sous l'eau et perd presque autant que le buy & hold, comme dans E28 et NP-28.

## Tests écrits avant le lancement (données simulées)
- Transplantation : longueur, dates après la dernière clôture, remise à l'échelle exacte.
- Un krach simulé déclenche l'arrêt et fait perdre moins que le buy & hold ; un scénario calme ne déclenche rien (test du test).
- Verrou ; plages valides.

## Risques et biais connus
- **Épisodes déjà vus** et choisis parce qu'ils sont parmi les pires connus : c'est voulu (scénarios de crise), ce n'est pas un échantillon.
- **Remise à l'échelle linéaire** : elle garde la forme mais pas la microstructure (gaps, fermetures, comme en 1914) ; les dates sont fictives.
- **Indices de prix**, cash à 0 % ; pas de dividendes, comme dans E11.

## Résultat
*Lancé le 21/12/2026 après validation (`python -m experiences.e39_scenarios`) ; sortie `resultats/experiences/e39_scenarios.csv`. Volatilité EWM du S&P 500 à la dernière clôture (18/12/2026) : **26,9 %**.*

| Scénario | Facteur d'échelle | Perte max. stratégie | Perte max. buy & hold | Pire semaine | Plus longue durée sous l'eau | Position moyenne | Séance de l'arrêt (−9 %) |
|---|---|---|---|---|---|---|---|
| Nikkei 1990–1992 | 3,07 | −49 % | −98 % | −9,3 % | 738 / 739 séances | 0,19 | 33 |
| Nikkei 2000–2003 | 1,31 | −48 % | −74 % | −6,2 % | 916 / 985 | 0,42 | 87 |
| S&P 500 2008–2009 | 1,68 | −25 % | −76 % | −4,5 % | 504 / 505 | 0,32 | 123 |
| FTSE 2008–2012 | 1,54 | −28 % | −64 % | −9,9 % | 1 260 / 1 262 | 0,47 | 14 |
| S&P 500 2020 | 2,15 | −16 % | −62 % | −10,8 % | 133 / 253 | 0,31 | 38 |
| Hang Seng 2018–2024 | 2,38 | −46 % | −91 % | −7,7 % | 1 703 / 1 722 | 0,27 | 29 |

- **L'arrêt de sécurité se déclenche dans les six scénarios**, entre la 14e séance (FTSE) et la 123e (S&P 500 2008, où l'exposition avait déjà baissé).
- **La stratégie perd 2 à 4 fois moins que le buy & hold**, mais reste sous l'eau presque toute la plage, sauf en 2020. Les baisses lentes (Nikkei, Hang Seng) coûtent le plus : −46 % à −49 %.
- **Prédiction** : juste pour les baisses lentes et pour le déclenchement de l'arrêt. Pour 2008, l'arrêt arrive plus tard que prévu (123e séance), parce que la position était déjà réduite.
- **Limite importante, apparue au rejeu** : la méthode fixée ramène chaque scénario à la volatilité *actuelle* du S&P 500, aujourd'hui élevée (26,9 %, plus du double de σ* = 12,7 %). Les rendements sont donc multipliés par 1,3 à 3,1, et certains chemins deviennent extrêmes (buy & hold −98 % pour le Nikkei 1990–1992). Ces chiffres décrivent un « épisode qui partirait d'un marché déjà agité », pas un épisode type. Une sensibilité ramenée à σ* serait un nouveau calcul sur données de test : à valider par Victor avant tout lancement.
- **Essais** : 0 ; tests : 0.

## Écarts au protocole
- Aucun.
- **Date corrigée** : ce protocole et son résultat portaient la date du 22/12/2026 ; tout s'est passé le **21/12/2026**. Erreur de datation de ma part, corrigée le jour même ; aucun calcul n'est touché.
