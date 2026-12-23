# E49 — Règle d'univers, écrite et commitée avant tout téléchargement

*23/12/2026. Règle de Victor ; les seuils de qualité et les précisions marquées « (ajout) » sont proposés par Claude. Au moment du commit, aucune donnée de ces indices n'a été téléchargée ni regardée dans le projet. Code : `experiences/e49_univers.py`.*

## Périmètre
- **Exclu** : tout indice dont le périmètre comprend la France (CAC, Euro Stoxx, STOXX Europe, MSCI Europe ou Monde).
- **Gardé** : l'indice national d'un autre pays, même s'il contient quelques sociétés françaises ou cotées aussi à Paris.
  - **AEX, déclaré** : Unibail-Rodamco jusqu'en mars 2023, Air France-KLM un temps, ArcelorMittal.
  - **IBEX 35, déclaré** : ArcelorMittal, coté aussi à Paris.

## Listes
| Rang | Indice | Symbole Yahoo |
|---|---|---|
| 1 | AEX (Pays-Bas) | `^AEX` |
| 2 | IBEX 35 (Espagne) | `^IBEX` |
| 3 | OMX Stockholm 30 (Suède) | `^OMX` |
| 4 | S&P/ASX 200 (Australie) | `^AXJO` |
| 5 | KOSPI (Corée du Sud) | `^KS11` |
| 6 | TAIEX (Taïwan) | `^TWII` |
| 7 | Bovespa (Brésil) | `^BVSP` |
| 8 | IPC (Mexique) | `^MXX` |

**Remplaçants, dans cet ordre** : Straits Times (`^STI`), BSE Sensex (`^BSESN`), Jakarta Composite (`^JKSE`), KLCI (`^KLSE`). Un remplaçant n'est téléchargé que si une place est libre.

**Une seule source** (ajout) : l'API « chart » de Yahoo Finance, comme pour les sept indices déjà utilisés. Si un symbole ne rend rien avant 2008, l'indice sort ; je ne cherche ni autre source, ni autre version de l'indice.

## Quand un indice sort
Il sort **seulement** s'il a moins de 10 ans de données avant 2008 ou s'il échoue aux contrôles ci-dessous. On prend alors le remplaçant suivant, jusqu'à huit. **Moins de six indices au total : arrêt.**

**Aucun rendement moyen, aucune baisse et aucune performance ne sont regardés.** Le rapport ne contient que des dates, des nombres de séances et des nombres de défauts.

## Contrôles de qualité (seuils fixés ici)
La série part du 01/01/1990 (comme les sept indices), ou de sa première clôture.
**Hyperinflation** (ajout) : elle part de la fin de l'hyperinflation si le pays en a connu une après 1990. À ma connaissance, cela ne concerne que le Brésil : **Bovespa à partir du 01/07/1994** (plan Real).

**1. Défauts localisés** : la série retenue commence juste après le dernier d'entre eux.
- clôture nulle ou négative ;
- plus de **15 jours** de calendrier entre deux clôtures ;
- **5 clôtures identiques** de suite ou plus ;
- variation de plus de **50 %** en un jour, dans un sens ou l'autre (changement de base, par exemple une division par 10) ;
- variation de plus de **20 %** annulée à **80 %** ou plus à la séance suivante (prix erroné). Une forte variation non annulée est gardée : ce peut être un vrai krach.

**2. Ancienneté** : la série retenue commence au plus tard le **31/12/1997**.

**3. Contrôles d'ensemble**, sur la série retenue :
- au moins **230 séances** dans chaque année de 1998 à 2007 ;
- au plus **2 %** de variations exactement nulles ;
- au plus **5 dates en double** (la première clôture est gardée).

Les séances du samedi sont gardées (il y en avait à Séoul et à Taipei) et comptées.

## Verrou
- **Le premier téléchargement s'arrête au 31/12/2007** : l'après-2007 n'est pas sur le disque avant la validation du protocole E49.
- Le chargeur refuse toute date après 2007 tant que la ligne de statut du protocole n'est pas validée par Victor.
- **Au lancement**, second téléchargement complet : l'avant-2008 doit redonner les mêmes clôtures, sinon arrêt. Les mêmes contrôles sont appliqués à 2008–2026 (230 séances par année pleine, de 2008 à 2025). Un indice qui échoue est retiré, **sans remplaçant**, et publié avec la raison. Moins de six : arrêt.

## Limites déclarées
- Pas de seconde source pour vérifier les prix.
- Indices de prix, sauf le Bovespa, qui réinvestit les dividendes (comme le DAX parmi les sept).
- Indices en monnaie locale, sans conversion.
- Les crises (1998, 2000–2003, 2008, 2020, 2022) sont en partie communes avec les sept indices d'E46.

## Résultat
Publié dans [`e49_univers.md`](../resultats/donnees/e49_univers.md) : indices retenus, exclus avec la raison, remplaçants non consultés.
