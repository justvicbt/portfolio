"""Expérience 0 — Combien de performance l'anticipation fabrique-t-elle dans un backtest de régimes ?

    python -m experiences.e00_anticipation

Question : l'audit des dépôts GitHub montre des régimes décodés sur toute la série (Viterbi,
probabilités lissées, `predict()` des jump models) puis utilisés comme signal. On mesure ici, sur le
même marché, le même modèle et la même règle, l'écart entre quatre niveaux d'honnêteté :

  A. « GitHub typique » : modèle ajusté sur TOUT l'historique, régimes décodés sur toute la série.
  B. Ajusté sur l'entraînement seulement, mais régimes du test décodés d'un bloc (lissage).
  C. Honnête : ajusté sur l'entraînement, inférence en ligne (filtrée) jour après jour.
  D. Honnête + délai d'exécution supplémentaire de 1, 2, 3, 5 jours (hypothèse H4 du plan).

Règle de trading identique partout : investi à 100 % si le régime de la veille est « haussier »,
sinon en cash (rendement nul), 10 points de base par changement de position.

Données : Nasdaq-100 journalier 1985-2024, fourni avec l'exemple du dépôt jump-models (Apache 2.0).
Ce n'est PAS un test de stratégie à garder : c'est la mesure d'un biais. Un seul marché, un seul
découpage, des paramètres repris de l'exemple de la bibliothèque (pas d'optimisation ici).
"""
import io

import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM
from jumpmodels.jump import JumpModel
from scipy.special import logsumexp

from veille.config import RACINE
from veille.http import obtenir

URL_DONNEES = ("https://raw.githubusercontent.com/Yizhan-Oliver-Shu/jump-models/master/"
               "examples/nasdaq/data/NDX.csv")
SORTIE = RACINE / "resultats" / "experiences"
DEBUT_TRAIN, FIN_TRAIN = "1990-01-01", "2007-12-31"
DEBUT_TEST, FIN_TEST = "2008-01-01", "2024-09-27"
COUT = 0.0010           # par changement de position (aller ou retour), en fraction du capital
PENALITE_SAUT = 50.0    # valeur de l'exemple de la bibliothèque
DELAIS = (0, 1, 2, 3, 5)


# ---------- Données et variables (toutes causales : moyennes exponentielles du passé) ----------

def charger() -> pd.Series:
    texte = obtenir(URL_DONNEES, json_attendu=False)
    df = pd.read_csv(io.StringIO(texte), parse_dates=["date"], index_col="date")
    return df["ret"].dropna()


def variables(ret: pd.Series) -> pd.DataFrame:
    """Les variables de l'exemple jump-models : rendement, écart à la baisse et ratio de Sortino lissés."""
    v = {}
    for hl in (5, 20, 60):
        moyenne = ret.ewm(halflife=hl).mean()
        baisse = np.sqrt(np.minimum(ret, 0.0).pow(2).ewm(halflife=hl).mean())
        v[f"ret_{hl}"] = moyenne
        v[f"dd_log_{hl}"] = np.log(baisse)
        v[f"sortino_{hl}"] = moyenne / baisse
    return pd.DataFrame(v).replace([np.inf, -np.inf], np.nan).dropna()


def standardiser(X: pd.DataFrame, ref: pd.DataFrame) -> pd.DataFrame:
    """Écrêtage à ±3 écarts-types puis centrage-réduction, avec les statistiques de `ref` seulement."""
    m, s = ref.mean(), ref.std()
    return ((X.clip(m - 3 * s, m + 3 * s, axis=1) - m) / s)


# ---------- Modèles ----------

def hmm_ajuste(X: pd.DataFrame, ret: pd.Series) -> tuple[GaussianHMM, int]:
    """HMM à 2 états, meilleur de 10 initialisations. Renvoie le modèle et l'état « haussier »."""
    modeles = []
    for graine in range(10):
        m = GaussianHMM(n_components=2, covariance_type="full", n_iter=500, random_state=graine)
        m.fit(X.values)
        modeles.append((m.score(X.values), m))
    m = max(modeles, key=lambda t: t[0])[1]
    etats = m.predict(X.values)
    moyennes = [ret.loc[X.index][etats == k].mean() for k in range(2)]
    return m, int(np.argmax(moyennes))


def hmm_filtre(m: GaussianHMM, X: pd.DataFrame) -> np.ndarray:
    """Probabilités filtrées P(état_t | x_1..x_t) : récurrence avant seule, sans retour arrière."""
    log_em = m._compute_log_likelihood(X.values)
    log_A = np.log(m.transmat_)
    alpha = np.log(m.startprob_) + log_em[0]
    sortie = np.empty_like(log_em)
    sortie[0] = alpha - logsumexp(alpha)
    for t in range(1, len(X)):
        alpha = logsumexp(sortie[t - 1][:, None] + log_A, axis=0) + log_em[t]
        sortie[t] = alpha - logsumexp(alpha)
    return np.exp(sortie)


def jm_ajuste(X: pd.DataFrame, ret: pd.Series) -> JumpModel:
    jm = JumpModel(n_components=2, jump_penalty=PENALITE_SAUT, cont=False, random_state=0)
    jm.fit(X, ret.loc[X.index], sort_by="cumret")   # état 0 = meilleur rendement cumulé
    return jm


# ---------- Backtest ----------

def backtest(haussier: pd.Series, ret: pd.Series, delai: int = 0) -> pd.Series:
    """Position décidée à la clôture t (avec `delai` jours de retard), rendement gagné en t+1."""
    pos = haussier.astype(float).shift(1 + delai).reindex(ret.index).fillna(0.0)
    couts = pos.diff().abs().fillna(pos.iloc[0]) * COUT
    return pos * ret - couts


def mesures(r: pd.Series, pos: pd.Series | None = None) -> dict:
    an = 252
    cumul = (1 + r).cumprod()
    dd = (cumul / cumul.cummax() - 1).min()
    sortie = {"rendement_annuel": (cumul.iloc[-1] ** (an / len(r)) - 1),
              "volatilite": r.std() * np.sqrt(an),
              "sharpe": r.mean() / r.std() * np.sqrt(an),
              "drawdown_max": dd}
    if pos is not None:
        sortie["bascules_par_an"] = pos.diff().abs().sum() / (len(r) / an)
        sortie["part_investie"] = pos.mean()
    return sortie


def ic_ecart_sharpe(r1: pd.Series, r2: pd.Series, n: int = 2000, bloc: int = 20,
                    graine: int = 0) -> tuple[float, float, float]:
    """Écart de Sharpe r1 − r2 et son intervalle à 95 % par bootstrap par blocs appariés.

    Les deux séries sont rééchantillonnées avec les MÊMES jours : l'écart est bien plus précis
    que chaque Sharpe pris seul, car le bruit du marché commun s'annule en partie.
    """
    a = np.column_stack([r1.values, r2.values])
    T = len(a)
    rng = np.random.default_rng(graine)
    def sh(x):
        return x.mean(axis=0) / x.std(axis=0) * np.sqrt(252)
    ecarts = np.empty(n)
    debuts_max = T - bloc                # non circulaire : bords sous-pondérés (FAI-24, E35)
    for i in range(n):
        debuts = rng.integers(0, debuts_max, size=T // bloc + 1)
        idx = (debuts[:, None] + np.arange(bloc)).ravel()[:T]
        s = sh(a[idx])
        ecarts[i] = s[0] - s[1]
    s = sh(a)
    return float(s[0] - s[1]), float(np.quantile(ecarts, 0.025)), float(np.quantile(ecarts, 0.975))


def main() -> None:
    SORTIE.mkdir(parents=True, exist_ok=True)
    ret = charger()
    X_brut = variables(ret)
    X_train_brut = X_brut.loc[DEBUT_TRAIN:FIN_TRAIN]
    X_train = standardiser(X_train_brut, X_train_brut)
    X_test = standardiser(X_brut.loc[DEBUT_TEST:FIN_TEST], X_train_brut)
    X_tout = standardiser(X_brut.loc[DEBUT_TRAIN:FIN_TEST], X_brut.loc[DEBUT_TRAIN:FIN_TEST])
    r_test = ret.loc[DEBUT_TEST:FIN_TEST]

    signaux: dict[str, pd.Series] = {}

    # --- HMM ---
    m_tout, h_tout = hmm_ajuste(X_tout, ret)
    signaux["HMM A · tout l'historique, Viterbi global"] = pd.Series(
        m_tout.predict(X_tout.values) == h_tout, index=X_tout.index).loc[DEBUT_TEST:]
    m, h = hmm_ajuste(X_train, ret)
    signaux["HMM B · entraînement seul, Viterbi sur le test"] = pd.Series(
        m.predict(X_test.values) == h, index=X_test.index)
    signaux["HMM B' · entraînement seul, lissé (avant-arrière)"] = pd.Series(
        m.predict_proba(X_test.values)[:, h] > 0.5, index=X_test.index)
    # Filtrage sur entraînement + test enchaînés, pour que le filtre démarre « chaud » en 2008.
    X_chaine = pd.concat([X_train, X_test])
    p_filtre = pd.Series(hmm_filtre(m, X_chaine)[:, h], index=X_chaine.index).loc[DEBUT_TEST:]
    signaux["HMM C · en ligne (filtré)"] = p_filtre > 0.5

    # --- Jump model ---
    jm_tout = jm_ajuste(X_tout, ret)
    signaux["JM A · tout l'historique, predict() global"] = pd.Series(
        np.asarray(jm_tout.predict(X_tout)) == 0, index=X_tout.index).loc[DEBUT_TEST:]
    jm = jm_ajuste(X_train, ret)
    signaux["JM B · entraînement seul, predict() sur le test"] = pd.Series(
        np.asarray(jm.predict(X_test)) == 0, index=X_test.index)
    en_ligne = np.asarray(jm.predict_online(X_chaine))
    signaux["JM C · en ligne (predict_online)"] = pd.Series(en_ligne == 0, index=X_chaine.index).loc[DEBUT_TEST:]

    lignes = [{"variante": "Buy & hold", "delai": 0, **mesures(r_test)}]
    series: dict[str, pd.Series] = {"Buy & hold": r_test}
    for nom, sig in signaux.items():
        delais = DELAIS if " C " in nom else (0,)
        for d in delais:
            r = backtest(sig, r_test, d)
            pos = sig.astype(float).shift(1 + d).reindex(r_test.index).fillna(0.0)
            modele = nom.split(" ")[0]
            libelle = nom if d == 0 else f"{modele} D · en ligne + {d} j de délai"
            series[libelle] = r
            lignes.append({"variante": libelle, "delai": d, **mesures(r, pos)})
    df = pd.DataFrame(lignes)
    df.to_csv(SORTIE / "e00_anticipation.csv", index=False)

    # Écarts de Sharpe appariés : chaque variante contre la version honnête du même modèle.
    comparaisons = []
    for modele, honnete in (("HMM", "HMM C · en ligne (filtré)"), ("JM", "JM C · en ligne (predict_online)")):
        for nom in series:
            if nom.startswith(modele + " ") and nom != honnete:
                comparaisons.append((nom, honnete))
        comparaisons.append((honnete, "Buy & hold"))
    ic = pd.DataFrame([(a, b, *ic_ecart_sharpe(series[a], series[b])) for a, b in comparaisons],
                      columns=["variante", "reference", "ecart_sharpe", "ic95_bas", "ic95_haut"])
    ic.to_csv(SORTIE / "e00_ecarts_sharpe.csv", index=False)

    with pd.option_context("display.width", 220, "display.max_colwidth", 60):
        print(df.round(3).to_string(index=False))
        print()
        print(ic.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
