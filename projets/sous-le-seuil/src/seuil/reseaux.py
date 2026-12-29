"""Un réseau est un groupe de tentatives reliées, de proche en proche, par au moins un compte commun."""


def relier(couples):
    """{tentative: réseau} à partir de couples (tentative, compte).

    Un réseau porte le numéro de sa plus petite tentative.
    """
    parent, premier = {}, {}

    def racine(t):
        while parent[t] != t:
            parent[t] = parent[parent[t]]
            t = parent[t]
        return t

    for tentative, compte in couples:
        parent.setdefault(tentative, tentative)
        a, b = racine(tentative), racine(premier.setdefault(compte, tentative))
        parent[max(a, b)] = min(a, b)
    return {t: racine(t) for t in parent}
