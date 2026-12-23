# E49 : univers retenu et indices exclus

Produit par `python -m experiences.e49_univers` le 23/12/2026, avec la [règle](../../docs/e49_univers.md) commitée avant le téléchargement. Yahoo Finance, API « chart »,
**coupée au 31/12/2007**. Les séries restent dans `data/e49/` (non versionné). Aucun rendement moyen, aucune baisse, aucune performance n'a été calculé.

**8 indices retenus** : AEX, IBEX, ASX200, KOSPI, TAIEX, BOVESPA, IPC, STI.

| code | symbole | statut | raison | premiere_date | debut_retenu | derniere_date | seances | doublons | trous | changements d'unité | prix non positifs | clôtures identiques | sauts annulés | seances_min_par_an | part_variations_nulles | samedis | sha256_16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AEX | ^AEX | retenu |  | 1992-10-12 | 1992-10-12 | 2007-12-31 | 3871 | 0 | 0 | 0 | 0 | 0 | 0 | 252 | 0.0015 | 0 | 309a71c804796b0c |
| IBEX | ^IBEX | retenu |  | 1993-07-12 | 1993-07-12 | 2007-12-28 | 3629 | 0 | 0 | 0 | 0 | 0 | 0 | 248 | 0.003 | 0 | e9a16312a4eb05c7 |
| OMXS30 | ^OMX | exclu | aucune donnée avant 2008 dans cette source |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| ASX200 | ^AXJO | retenu |  | 1992-11-23 | 1992-11-23 | 2007-12-31 | 3824 | 0 | 0 | 0 | 0 | 0 | 0 | 251 | 0.0037 | 0 | 662ea1ddd1459964 |
| KOSPI | ^KS11 | retenu |  | 1996-12-11 | 1996-12-11 | 2007-12-28 | 2718 | 0 | 0 | 0 | 0 | 0 | 0 | 241 | 0.0007 | 0 | 95bf3a370157f6b2 |
| TAIEX | ^TWII | retenu |  | 1997-07-02 | 1997-07-02 | 2007-12-31 | 2584 | 0 | 0 | 0 | 0 | 0 | 0 | 241 | 0.0004 | 0 | 4dce217f899682f2 |
| BOVESPA | ^BVSP | retenu |  | 1994-07-04 | 1994-07-04 | 2007-12-28 | 3341 | 0 | 0 | 0 | 0 | 0 | 0 | 245 | 0.0033 | 0 | 3efe026aaa0e0380 |
| IPC | ^MXX | retenu |  | 1991-11-08 | 1991-11-08 | 2007-12-31 | 4036 | 0 | 0 | 0 | 0 | 0 | 0 | 249 | 0.0012 | 0 | 2d7c9e727f4f093c |
| STI | ^STI | retenu |  | 1990-01-02 | 1990-01-02 | 2007-12-31 | 4503 | 0 | 0 | 0 | 0 | 0 | 0 | 250 | 0.0031 | 0 | 14b780aaf2e8e29e |
| SENSEX | ^BSESN | non consulté | remplaçant non consulté |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| JKSE | ^JKSE | non consulté | remplaçant non consulté |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| KLCI | ^KLSE | non consulté | remplaçant non consulté |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
