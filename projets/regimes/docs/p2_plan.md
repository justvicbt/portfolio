# P2 — Plan en une page

*23/12/2026, à relire par Victor. P1 n'est pas modifié. Titre de travail : « Le ciblage de volatilité bouge-t-il au mauvais moment pendant les baisses ? »*

## Le résultat, puis sa portée (P37)
> Sur huit indices jamais utilisés, les mouvements d'exposition du ciblage de volatilité ont coûté en moyenne 6,9 % de la perte pendant les baisses d'au moins 10 %, face à une exposition constante de même moyenne (effet −0,069, IC à 95 % par grappes [−0,108 ; −0,029]).
>
> L'hypothèse H86 est **répliquée, pas démontrée** : 63 épisodes sur 69 partagent les crises des sept indices où elle est née, et seule la réserve 1885–1984 ne partage aucune de ces crises ; son histoire est connue, mais l'effet n'y a pas été mesuré dans ce projet.

## Question
Pendant une baisse, réduire l'exposition quand la volatilité monte protège-t-il mieux qu'une exposition constante de même moyenne ?

## Données et mesure
- Sept indices, 56 baisses, 1990–2026 (naissance de l'hypothèse) ; huit autres, 69 baisses, choisis par une règle commitée avant le téléchargement ; à part, 49 secteurs américains avant 2008. **Réserve non lue** : États-Unis 1885–1984, CAC 40.
- **Effet du timing** = part de la perte évitée − part évitée par une exposition constante, égale à la moyenne tenue pendant l'épisode. Position à t + 2, 10 pb. Comparé à des nuls GARCH et GJR ; IC par grappes de crises.

## Résultats
| | Ce que l'expérience apporte | Statut |
|---|---|---|
| **E40** | Le timing fait deux tiers de l'erreur d'une loi simple de protection | exploratoire |
| **E46** | Le coût suit la vitesse de la baisse : 0,53 [0,30 ; 0,72] | exploratoire |
| **E30** | Ce lien disparaît sur les secteurs : 0,08 [−0,11 ; +0,27] | non répliqué |
| **E47** | Le coût n'est pas plus fort en état de rebond | abandonnée |
| **E48** | Effet moyen −0,099 [−0,159 ; −0,052] ; il annule le gain d'une exposition plus basse ; frais : 17 % | née de ces données |
| **E49** | Effet moyen −0,069 [−0,108 ; −0,029] sur huit autres indices | **répliquée, pas démontrée** |

## Limites
- **Mêmes crises** : 6 épisodes sur 69 seulement sont loin des creux d'E46.
- **Contrôles de la revue n°5, faits après coup** (refaits ici, mêmes valeurs) :

| `e49_episodes.csv` | Effet | IC par grappes |
|---|---|---|
| Sans le Straits Times (59) | −0,055 | [−0,090 ; −0,017] |
| Sans les creux de 2008–2009 (61) | −0,076 | [−0,119 ; −0,028] |
| **Creux après 2007 (45) : effet non établi** | **−0,040** | **[−0,085 ; +0,008]** |
| Écart avec l'exposition moyenne de toute la période, quinze indices (125) | −0,012 | [−0,089 ; +0,060] |

- **Le ciblage entier n'est pas jugé** : c'est ce que dit la dernière ligne.
- **A priori contraire** : Moreira et Muir (2017), sur le marché américain depuis 1926, soutiennent que la stratégie sort au krach et rachète à temps.
- **Histoire connue de la réserve** : 1929–1932, et les dates de baisses de Maheu, McCurdy et Song.
- Nuls sans rebonds groupés ; baisses datées après coup ; indices, pas des fonds.

## Test final
**H86 en tête, H84 en secondaire (D18)**, sur US 1885–1984 ; CAC 40 en secondaire. Estimation, pas test confirmatoire : 88 % de puissance si l'effet vaut −0,10, 27 % s'il vaut −0,05. Voir le [brouillon OSF](osf_brouillon.md) et le [code verrouillé](protocoles/E15_test_final.md).

## Ce qui quitterait P1
- **Section 6** : « Protection par épisode (E21, E28) », « Exposition et timing (E40, E46) », « Timing et vitesse de la baisse (E46, E47, E30) ». **Résumé** : la phrase sur les baisses lentes. **Annexes** : lignes E21, E28, E30, E40, E45 à E49 ; H57, H65, H84, H85 v2, H86.
- **Resterait** : placebos (E12, E36), variantes et prudence (E20, E22, E44), coûts et rendement total (E05, E13).
- **À corriger alors** : « l'hypothèse passe en tête du test final » (H84), faux depuis D18.
