# Sources de données

État des lieux pour la suite. **Rien ici n'a encore été téléchargé ni testé, sauf mention contraire.** Les conditions d'utilisation, les limites d'API et les historiques changent : il faut tout vérifier avant de s'engager. Règle du projet : chaque jeu de données est versionné (date de téléchargement, hash, source) et ne quitte jamais `data/`, qui n'est pas commité.

## Déjà utilisé

| Données | Source | Période | Remarques |
|---|---|---|---|
| Nasdaq-100 (indice), journalier | Fichier `NDX.csv` de l'exemple du dépôt [jump-models](https://github.com/Yizhan-Oliver-Shu/jump-models) (Apache 2.0), téléchargé depuis raw.githubusercontent.com | 1985-10 → 2024-09 | Origine Yahoo Finance. Indice de prix sans dividendes. Suffisant pour mesurer un biais, pas pour un backtest final. |

## Panel multi-marchés téléchargé le 18/12/2026 (session 5)

Script : `python -m experiences.marches` → `data/marches/*.csv` (non versionné), provenance et empreintes dans `data/SOURCES.md` (non versionné), rapport versionné : [`resultats/donnees/qualite_marches.md`](../resultats/donnees/qualite_marches.md).

| Code | Marché | Symbole Yahoo | Depuis | Rôle |
|---|---|---|---|---|
| SPX | S&P 500 | `^GSPC` | 1985-01-02 | Réplication (H12) |
| DAX | DAX | `^GDAXI` | 1987-12-30 | Réplication. **Indice de rendement total** (dividendes réinvestis), alors que les autres sont des indices de prix |
| N225 | Nikkei 225 | `^N225` | 1985-01-02 | Réplication |
| FTSE | FTSE 100 | `^FTSE` | 1985-01-02 | Réplication |
| CAC | CAC 40 | `^FCHI` | 1990-03-01 | **Réservé au test final** (décision de Victor, 18/12/2026) : ne jamais en calculer ni en afficher de performance avant le test final unique |
| NDX | Nasdaq-100 | `^NDX` | 1985-10-01 | Contrôle de la source |

**Décisions de Victor (18/12/2026)** : les 3 marchés de Shu et al. 2024, plus le FTSE 100 ; le CAC 40 réservé ; Yahoo Finance comme source, faute d'alternative (Stooq bloque les téléchargements automatiques depuis 2026, constaté le 18/12/2026).

**Contrôle qualité** (checklist ci-dessous) :
- [x] Dates : aucun doublon, aucun jour de week-end, aucun prix ≤ 0. Les valeurs nulles renvoyées par Yahoo (jours fériés : 147 à 334 selon le marché) sont retirées.
- [x] Trous de plus de 5 jours vérifiés : jours fériés (Nikkei : Nouvel An, Golden Week, Silver Week ; plus long trou de 11 jours en mai 2019, congés de l'avènement impérial ; S&P et Nasdaq : 7 jours après le 11 septembre 2001).
- [x] Valeurs aberrantes : un seul rendement au-delà de ±20 % sur les marchés non réservés, le 19/10/1987 sur le S&P 500 (−20,5 %, krach réel). Le CAC 40 n'en a aucun (simple comptage).
- [x] Rendements exactement nuls : 0 à 18 par marché, dispersés sur les années (prix figés ou arrondis isolés), négligeables.
- [x] **Source validée** : le Nasdaq-100 de Yahoo redonne le `NDX.csv` d'E00 (9 826 dates communes, écart maximal 5e-7, corrélation 1,000000).
- [ ] Prix ajustés : sans objet pour des indices. **Hétérogénéité** : le DAX inclut les dividendes, pas les autres. Comparer les marchés en écarts appariés à l'intérieur de chaque marché, jamais en niveaux entre marchés.
- [x] Biais du survivant : sans objet (indices).
- [x] Copie datée + empreinte : `data/SOURCES.md`.

**Limites** : API non officielle (les données peuvent changer d'un téléchargement à l'autre ; le cache fige celui du 18/12/2026). Historique quotidien Yahoo limité à 1985 avec cette requête. Pas de dividendes (sauf DAX), cash non rémunéré dans les backtests.

## Actions, indices, ETF (journalier)

| Source | Gratuit ? | Points forts | Limites / à vérifier |
|---|---|---|---|
| **Yahoo Finance** via `yfinance` | Oui (non officiel) | Indices et ETF depuis longtemps, prix ajustés | API non officielle qui casse régulièrement ; conditions d'usage ; ajustements de dividendes parfois faux. Toujours garder une copie datée. |
| **Stooq** (téléchargement CSV) | Oui | Historiques longs d'indices mondiaux, sans clé | Couverture et qualité à vérifier marché par marché. |
| **Tiingo** | Offre gratuite limitée | Données journalières propres, API officielle | Limites de requêtes ; clé API (à stocker dans `.env`, jamais commitée). |
| **Alpha Vantage** | Offre gratuite très limitée | API simple | Quelques requêtes par jour seulement. |
| **EODHD**, **Norgate Data** | Payant | Norgate : données sans biais du survivant (constituants historiques) | Utile seulement pour des stratégies sur actions individuelles. Les indices et ETF n'en ont pas besoin. |
| **CRSP via WRDS** | Accès par l'école ? | La référence académique | **À demander à l'INSEEC** : beaucoup d'écoles ont un accès WRDS. |
| **Interactive Brokers** (API historique) | Avec un compte | Mêmes données que l'exécution | Limites de rythme ; pratique pour la phase forward. |
| **Euronext / sites des émetteurs d'ETF** | Oui | Compositions, frais des ETF européens (PEA ou CTO) | Utile pour le choix du véhicule de production. |

## Réserve du second test final : US 1926–1984 (figée le 19/12/2026)

Revue critique FAI-08, choix de Victor : le CAC 40 est très corrélé au DAX et au FTSE déjà vus, donc on réserve aussi une **ère jamais touchée**.
- Source : facteurs Fama-French quotidiens (Kenneth French Data Library), marché = Mkt-RF + RF, dividendes compris.
- Script : `python -m experiences.reserve_us` → zip dans `data/reserve/` (non versionné), rapport [`resultats/donnees/reserve_us.md`](../resultats/donnees/reserve_us.md).
- **SHA-256 du zip téléchargé le 19/12/2026 : `22ddbe90cb8a14084074524f6c5c2b7d64f79ae31c7575143cefc0e68e0199fa`.**
- Structure de 1926-07-01 à 1984-12-31 : 15 821 séances, 0 doublon, 0 cellule vide ou non numérique, 1 158 samedis (la bourse ouvrait le samedi jusqu'en 1952), 1 trou de plus de 5 jours (12 jours, mars 1933). **Aucune statistique de rendement calculée.**
- **Interdit avant le test final (E15)** : lire ou calculer un rendement de 1926–1984. Les années 1985 et suivantes du même fichier ne sont pas réservées (utiles pour E13, rendement total US).

## Séries longues et facteurs (mensuel surtout)

| Source | Contenu | Usage |
|---|---|---|
| **Kenneth French Data Library** | Facteurs Fama-French, momentum, portefeuilles depuis 1926 (journalier depuis 1926 pour certains) | Plus de crises dans l'historique (1929, 1987…) : utile pour P6 et le piège 4 |
| **AQR Data Sets** | Time Series Momentum, *Century of Factor Premia*, facteurs mensuels | Référence pour la stratégie de tendance (H29) |
| **Robert Shiller (Yale)** | S&P mensuel depuis 1871, dividendes, CAPE | Régimes très longs (mensuel) |

## Macro, taux, volatilité, stress

| Source | Séries utiles | Remarques |
|---|---|---|
| **FRED** (St. Louis Fed), API gratuite avec clé | `VIXCLS` (VIX), courbe des taux (`T10Y2Y`), spreads de crédit (`BAA10Y`, high yield), indice de stress financier (`STLFSI`) | Variables candidates pour le détecteur (P7, P8). Attention aux **révisions** : utiliser ALFRED (les vintages) pour les séries macro révisées. |
| **CBOE** (site, historiques CSV) | VIX, VIX3M (ex-VXV), VIX9D, SKEW | P8 : structure par terme. Vérifier la date de début de chaque série. |
| **BCE (ECB Data Portal)**, **Banque de France (Webstat)** | Taux, spreads européens, CISS (indice de stress systémique de la BCE) | Équivalent européen de FRED |

## Crypto

| Source | Contenu | Remarques |
|---|---|---|
| **Binance Public Data** (`data.binance.vision`) | Klines spot et futures (de la minute au mois), historiques de funding des perpétuels (à vérifier), trades agrégés | Gratuit, fichiers mensuels et journaliers. La meilleure source pour P17, P34, P35. |
| **CCXT** (bibliothèque Python) | API unifiée de nombreuses plateformes | Exécution et collecte ; limites propres à chaque plateforme. |
| **Deribit** (API publique) | Options BTC et ETH, indice DVOL (volatilité implicite) | Équivalent crypto du VIX pour P8. |
| **CoinGecko / CoinMarketCap** | Prix agrégés, capitalisations | Moins fiables pour le backtest (agrégation). |
| **Coinglass, Kaiko, Amberdata** | Funding, open interest, liquidations, carnets | Souvent payant ; Kaiko est la référence institutionnelle. |

## Coûts et liquidité (pour E05)

| Besoin | Piste de source |
|---|---|
| Spreads historiques d'ETF (QQQ, SPY) en 2008 et 2020 | TAQ via WRDS (accès école ?) ; à défaut, approximation par l'estimateur de Corwin & Schultz (2012), à partir des plus hauts et plus bas journaliers |
| Frais du broker | Grilles publiques IBKR, frais réels mesurés en forward |

## Checklist qualité (à appliquer à chaque nouveau jeu)

- [ ] Dates : fuseau horaire, jours fériés, doublons, trous.
- [ ] Prix ajustés : splits et dividendes vérifiés sur 3 dates connues.
- [ ] Valeurs aberrantes : rendements journaliers au-delà de ±20 % vérifiés un par un.
- [ ] Biais du survivant : la liste d'actifs était-elle connue à chaque date ?
- [ ] Révisions : la valeur disponible à la date T est-elle celle de la base (ALFRED pour la macro) ?
- [ ] Copie datée + hash dans `data/`, provenance notée dans un `data/SOURCES.md` (non commité si la licence l'interdit).

## Proposition de panel pour H12 et P6 (à valider)

S&P 500, Nasdaq-100, Euro Stoxx 50 (ou CAC 40), Nikkei 225, FTSE 100, MSCI EM (via un ETF), or, obligations US 10 ans (via un ETF ou un indice), BTC. Cela fait 9 séries, avec des crises différentes : 1987, 1990 au Japon, 1997–1998, 2000–2002, 2008, 2011 en Europe, 2015 en Chine, 2018 et 2022 en crypto, 2020, 2022.
