"""Le dessin de chaque réseau pour le site."""

import math

import networkx as nx
import numpy as np


def places(paiements):
    """{compte: (x, y)}, entiers entre 8 et 92, à partir de couples (payeur, payé).

    Chaque morceau relié est dessiné à part, puis rangé. Les comptes sont des nombres : avec du texte,
    l'ordre des ensembles, donc le dessin, changerait d'un lancement à l'autre.
    """
    graphe = nx.Graph()
    for de, vers in paiements:
        graphe.add_nodes_from((de, vers))
        if de != vers:
            graphe.add_edge(de, vers)

    morceaux = []
    for comptes in nx.connected_components(graphe):
        morceau = graphe.subgraph(comptes).copy()
        n = len(morceau)
        if n == 1:
            place, rayon = {next(iter(morceau)): np.zeros(2)}, 0.35
        elif n == 2:
            a, b = morceau.nodes
            place, rayon = {a: np.array([-1.0, 0.0]), b: np.array([1.0, 0.0])}, 0.6
        else:
            place = (nx.kamada_kawai_layout(morceau) if n <= 80
                     else nx.spring_layout(morceau, seed=3, k=1.6 / math.sqrt(n), iterations=300))
            points = np.array(list(place.values()))
            centre = points.mean(axis=0)
            etendue = np.abs(points - centre).max() or 1
            place, rayon = {c: (p - centre) / etendue for c, p in place.items()}, 0.62 * math.sqrt(n) ** 0.95
        morceaux.append((rayon, place))
    morceaux.sort(key=lambda m: -m[0])
    ensemble = ranger(morceaux)

    points = np.array(list(ensemble.values()), float)
    bas, haut = points.min(axis=0), points.max(axis=0)
    points = (points - (bas + haut) / 2) / ((haut - bas).max() or 1) * 84 + 50
    return {c: (int(round(a)), int(round(b))) for c, (a, b) in zip(ensemble, points)}


def ranger(morceaux):
    """Les morceaux (rayon, places), du plus grand au plus petit, posés sans se toucher."""
    if len(morceaux) == 1:
        return morceaux[0][1]
    ensemble = {}
    if all(len(place) <= 2 for _, place in morceaux):
        colonnes = 1 if len(morceaux) <= 5 else 2
        lignes = math.ceil(len(morceaux) / colonnes)
        pas = min(1.0, 2.6 / max(1, lignes - 1)) if colonnes == 1 else 1.0
        for i, (_, place) in enumerate(morceaux):
            for c, p in place.items():
                ensemble[c] = np.array([i // lignes * 2.8 + p[0], i % lignes * pas + p[1]])
        return ensemble
    largeur = math.sqrt(sum((2 * rayon) ** 2 for rayon, _ in morceaux)) * 1.15
    x = y = hauteur = 0
    for rayon, place in morceaux:
        if x + 2 * rayon > largeur and x > 0:
            x, y, hauteur = 0, y + hauteur, 0
        serre = rayon * (0.66 if len(place) == 2 else 0.86)
        for c, p in place.items():
            ensemble[c] = np.array([x + rayon + p[0] * serre, y + rayon + p[1] * serre])
        x, hauteur = x + 2 * rayon, max(hauteur, 2 * rayon)
    return ensemble
