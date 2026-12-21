"""Harnais anti-anticipation : exécuter un calcul de signaux et vérifier que le futur ne l'influence pas.

    from outils.anticipation import verifier_anticipation
    rapport = verifier_anticipation(calcul, donnees)

`calcul(donnees) -> Series ou DataFrame indexé par date`. Pour chaque date T testée :
  1. troncature : calcul(donnees[:T]) en T doit valoir calcul(donnees) en T ;
  2. perturbation du futur : on remplace tout ce qui est APRÈS T (rendements rééchantillonnés, signe
     inversé, amplitude ×5, prix constant) ; le résultat en T ne doit pas bouger.

ATTENTION : un rapport « aucune fuite vue » ne prouve PAS l'absence d'anticipation. Le test n'essaie
que certaines dates et certaines perturbations (Fonseca 2026, arXiv 2607.04958, théorème 3). Seules
les colonnes `ret` et `close` sont perturbées : une fuite qui passe par une autre colonne n'est vue
que par la troncature. Un calcul qui plante sur des données perturbées (ex. variance nulle avec
`prix_constant`) est noté dans `Rapport.erreurs` : cet essai n'a rien testé.
L'outil s'applique à une fonction de signal qui renvoie une valeur pour chaque date, pas à une boucle
de backtest qui associe le signal au rendement du lendemain (elle s'arrête la veille de la fin).

Protocole de validation : docs/protocoles/E08_harnais_troncature.md.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

PERTURBATIONS = ("reechantillonnage", "signe_inverse", "amplitude_x5", "prix_constant")


@dataclass
class Rapport:
    fuite: bool
    dates_testees: int
    dates_fautives: list = field(default_factory=list)
    modes: list = field(default_factory=list)
    ecart_max: float = 0.0
    colonnes_fautives: set = field(default_factory=set)   # si le calcul renvoie un DataFrame
    erreurs: list = field(default_factory=list)   # (date, mode, exception) : calcul impossible, ni fuite ni preuve

    @property
    def premiere_date_fautive(self):
        return self.dates_fautives[0] if self.dates_fautives else None

    def __str__(self) -> str:
        err = f" {len(self.erreurs)} essai(s) en erreur, non testé(s)." if self.erreurs else ""
        if not self.fuite:
            return (f"Aucune fuite vue sur {self.dates_testees} dates "
                    f"(ce n'est PAS une preuve d'absence d'anticipation).{err}")
        return (f"FUITE : {len(self.dates_fautives)} date(s) fautive(s) sur {self.dates_testees}, "
                f"première le {self.premiere_date_fautive}, modes {sorted(set(self.modes))}, "
                f"écart max {self.ecart_max:.3g}"
                + (f", colonnes {sorted(self.colonnes_fautives)}" if self.colonnes_fautives else "") + f".{err}")


def perturber(donnees: pd.DataFrame, T, mode: str, rng: np.random.Generator) -> pd.DataFrame:
    """Copie de `donnees` où seules les lignes STRICTEMENT après T changent (colonnes ret et close)."""
    d = donnees.copy()
    apres = d.index > T
    n = int(apres.sum())
    if n == 0:
        return d
    if "ret" in d:
        passe = d.loc[~apres, "ret"].dropna().to_numpy()
        tirage = rng.choice(passe, size=n) if len(passe) else np.zeros(n)
        nouveau = {"reechantillonnage": tirage, "signe_inverse": -tirage,
                   "amplitude_x5": 5 * tirage, "prix_constant": np.zeros(n)}[mode]
        d.loc[apres, "ret"] = nouveau
    else:
        nouveau = None
    if "close" in d:
        base = d.loc[~apres, "close"].ffill().iloc[-1] if (~apres).any() else 1.0
        if nouveau is None:   # pas de colonne ret : facteur constant par mode
            nouveau = np.full(n, {"reechantillonnage": 0.01, "signe_inverse": -0.01,
                                  "amplitude_x5": 0.05, "prix_constant": 0.0}[mode])
        d.loc[apres, "close"] = base * np.cumprod(1 + nouveau)   # prix_constant : rendements nuls
    return d


def _valeur(resultat, T) -> np.ndarray:
    """Valeur(s) du résultat en T, en flottants ; NaN si T est absent."""
    if T not in resultat.index:
        n = resultat.shape[1] if isinstance(resultat, pd.DataFrame) else 1
        return np.full(n, np.nan)
    return np.atleast_1d(np.asarray(resultat.loc[T], dtype=float))


def _ecarts(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Écart élément par élément ; deux NaN au même endroit sont égaux, un seul NaN est un écart infini."""
    nan_a, nan_b = np.isnan(a), np.isnan(b)
    with np.errstate(invalid="ignore"):
        return np.where(nan_a | nan_b, np.where(nan_a == nan_b, 0.0, np.inf), np.abs(a - b))


def choisir_dates(index: pd.Index, max_dates: int) -> pd.Index:
    """Toutes les dates si elles sont assez peu nombreuses, sinon des dates régulièrement espacées."""
    if len(index) <= max_dates:
        return index
    return index[np.unique(np.linspace(0, len(index) - 1, max_dates).round().astype(int))]


def verifier_anticipation(calcul, donnees: pd.DataFrame, *, dates=None, chauffe: int | None = None,
                          max_dates: int = 500, perturbations=PERTURBATIONS, graine: int = 0,
                          tolerance: float = 1e-9, arret_premiere_fuite: bool = False) -> Rapport:
    """Version durcie : toutes les dates (ou `max_dates` régulièrement espacées) × troncature × perturbations.

    `dates` : dates candidates (par défaut, l'index après `chauffe` lignes, 10 % de la série).
    """
    if dates is None:
        chauffe = len(donnees) // 10 if chauffe is None else chauffe
        dates = donnees.index[chauffe:]
    dates = choisir_dates(pd.Index(dates), max_dates)
    rng = np.random.default_rng(graine)
    complet = calcul(donnees)
    colonnes = complet.columns if isinstance(complet, pd.DataFrame) else None
    rapport = Rapport(fuite=False, dates_testees=len(dates))
    for T in dates:
        ref = _valeur(complet, T)
        essais = [("troncature", lambda: calcul(donnees.loc[:T]))]
        essais += [(m, lambda m=m: calcul(perturber(donnees, T, m, rng))) for m in perturbations]
        for mode, faire in essais:
            try:
                resultat = faire()
            except Exception as exc:   # données perturbées dégénérées (ex. variance nulle) : noté, pas une fuite
                rapport.erreurs.append((T, mode, type(exc).__name__))
                continue
            ecarts = _ecarts(_valeur(resultat, T), ref)
            e = float(ecarts.max())
            if e > tolerance:
                if colonnes is not None:
                    rapport.colonnes_fautives |= set(colonnes[ecarts > tolerance])
                if not rapport.dates_fautives or rapport.dates_fautives[-1] != T:
                    rapport.dates_fautives.append(T)
                rapport.modes.append(mode)
                rapport.ecart_max = max(rapport.ecart_max, e)
                rapport.fuite = True
                if arret_premiere_fuite:
                    return rapport
    return rapport


def verifier_minimal(calcul, donnees: pd.DataFrame, *, dates=None, chauffe: int | None = None,
                     n_dates: int = 30, graine: int = 0, tolerance: float = 1e-9,
                     arret_premiere_fuite: bool = False) -> Rapport:
    """Version minimale (brouillon de la session 2) : troncature seule, `n_dates` dates tirées au hasard."""
    if dates is None:
        chauffe = len(donnees) // 10 if chauffe is None else chauffe
        dates = donnees.index[chauffe:]
    dates = pd.Index(dates)
    rng = np.random.default_rng(graine)
    tirees = dates[np.sort(rng.choice(len(dates), size=min(n_dates, len(dates)), replace=False))]
    return verifier_anticipation(calcul, donnees, dates=tirees, max_dates=len(tirees), perturbations=(),
                                 graine=graine, tolerance=tolerance, arret_premiere_fuite=arret_premiere_fuite)


# ---------- Version horodatée : plusieurs marchés, plusieurs fuseaux (NP-21, protocole E24) ----------

def instants_cloture(index: pd.Index, fuseau: str, heure: str) -> np.ndarray:
    """Instant UTC (datetime64[ns]) de la clôture de chaque date de `index`, heure locale `heure` (« HH:MM »)
    dans `fuseau` (zoneinfo, heure d'été comprise)."""
    h, m = (int(x) for x in heure.split(":"))
    locales = pd.DatetimeIndex(pd.to_datetime(index).normalize()) + pd.Timedelta(hours=h, minutes=m)
    return locales.tz_localize(fuseau).tz_convert("UTC").tz_localize(None).to_numpy()


def _horloge(donnees: pd.DataFrame, fermetures: dict, decision: tuple) -> np.ndarray:
    """Matrice (lignes, colonnes) des instants UTC où chaque cellule devient connue."""
    cols = [instants_cloture(donnees.index, *fermetures.get(c, decision)) for c in donnees.columns]
    return np.column_stack(cols)


def verifier_horodate(calcul, donnees: pd.DataFrame, fermetures: dict, decision: tuple, *, dates=None,
                      chauffe: int | None = None, max_dates: int = 500, perturbations=PERTURBATIONS, graine: int = 0,
                      tolerance: float = 1e-9, arret_premiere_fuite: bool = False) -> Rapport:
    """Comme `verifier_anticipation`, mais le futur se définit en HEURES, pas en dates.

    `fermetures` : {colonne: (fuseau, "HH:MM")} ; une colonne absente appartient au marché de décision.
    `decision` : (fuseau, "HH:MM") de la clôture où le signal est décidé.
    Pour une date T, l'instant de décision est la clôture du marché de décision en T ; une cellule est future si
    son marché clôture APRÈS cet instant (une clôture au même instant est supposée connue). Troncature : cellules
    futures mises à NaN, lignes après T retirées. Perturbations : cellules futures remplacées par un tirage des
    valeurs connues de la même colonne (signe inversé, ×5) ou par la dernière valeur connue (« prix_constant »).
    Avec une seule horloge, le futur est exactement « les lignes après T », comme la version par dates.
    """
    if dates is None:
        chauffe = len(donnees) // 10 if chauffe is None else chauffe
        dates = donnees.index[chauffe:]
    dates = choisir_dates(pd.Index(dates), max_dates)
    rng = np.random.default_rng(graine)
    horloge = _horloge(donnees, fermetures, decision)
    instant = pd.Series(instants_cloture(donnees.index, *decision), index=donnees.index)
    complet = calcul(donnees)
    colonnes = complet.columns if isinstance(complet, pd.DataFrame) else None
    rapport = Rapport(fuite=False, dates_testees=len(dates))
    valeurs = donnees.to_numpy(dtype=float)
    for T in dates:
        futur = horloge > instant.loc[T].to_datetime64()
        ref = _valeur(complet, T)
        tronque = donnees.mask(pd.DataFrame(futur, index=donnees.index, columns=donnees.columns)).loc[:T]
        essais = [("troncature", lambda: calcul(tronque))]
        for mode in perturbations:
            def perturbe(mode=mode):
                v = valeurs.copy()
                for j in range(v.shape[1]):
                    f = futur[:, j]
                    connus = v[~f, j][~np.isnan(v[~f, j])]
                    if not f.any() or not len(connus):
                        continue
                    tirage = rng.choice(connus, size=int(f.sum()))
                    v[f, j] = {"reechantillonnage": tirage, "signe_inverse": -tirage, "amplitude_x5": 5 * tirage,
                               "prix_constant": np.full(int(f.sum()), connus[-1])}[mode]
                return calcul(pd.DataFrame(v, index=donnees.index, columns=donnees.columns))
            essais.append((mode, perturbe))
        for mode, faire in essais:
            try:
                resultat = faire()
            except Exception as exc:
                rapport.erreurs.append((T, mode, type(exc).__name__))
                continue
            ecarts = _ecarts(_valeur(resultat, T), ref)
            e = float(ecarts.max())
            if e > tolerance:
                if colonnes is not None:
                    rapport.colonnes_fautives |= set(colonnes[ecarts > tolerance])
                if not rapport.dates_fautives or rapport.dates_fautives[-1] != T:
                    rapport.dates_fautives.append(T)
                rapport.modes.append(mode)
                rapport.ecart_max = max(rapport.ecart_max, e)
                rapport.fuite = True
                if arret_premiere_fuite:
                    return rapport
    return rapport


# ---------- Gravité d'une fuite, métrique par métrique (NP-40, protocole E38) ----------

def version_temps_reel(calcul, donnees: pd.DataFrame, dates) -> pd.Series:
    """Signal tel qu'il aurait été connu : en chaque date T de `dates`, calcul(données jusqu'à T) pris en T ; valeur
    gardée jusqu'à la date suivante (signal à changements peu fréquents, par exemple mensuel)."""
    valeurs = {T: float(np.asarray(calcul(donnees.loc[:T]).loc[T]).ravel()[0]) for T in dates}
    return pd.Series(valeurs).reindex(donnees.index).ffill()


def gravite_par_metrique(calcul, donnees: pd.DataFrame, dates, metriques: dict, rendement: str = "ret") -> dict:
    """Métriques de la stratégie position × rendement du lendemain, avec le signal complet (éventuellement fuyant)
    et avec sa version en temps réel ; renvoie {métrique: (complet, temps réel, écart)}. Un écart nul sur une
    métrique veut dire que la fuite ne la touche pas, pas que le calcul est propre."""
    r = donnees[rendement]
    complet = calcul(donnees)
    complet = complet.iloc[:, 0] if isinstance(complet, pd.DataFrame) else complet
    reel = version_temps_reel(calcul, donnees, dates)
    debut = pd.Index(dates)[0]
    sa, sb = (complet.shift(1) * r).loc[debut:], (reel.shift(1) * r).loc[debut:]
    communs = sa.notna() & sb.notna()                     # mêmes jours pour les deux stratégies
    sa, sb = sa[communs], sb[communs]
    out = {}
    for nom, f in metriques.items():
        a, b = f(sa, r), f(sb, r)
        out[nom] = (a, b, a - b)
    return out
