"""
EXPÉRIENCE 21 — GARDIEN + OR 50/50, rééquilibré chaque année (variante C choisie par le propriétaire le 13/12/2026).

Contexte : EXP18 (branche orion-thunder) a montré que « 50 % gardien BTC + 50 % or, rééquilibré chaque année »
divise la perte max par deux à rendement voisin (critère raté de peu : 56 % des réglages). Le propriétaire a choisi
cette variante. Ici, on la vérifie avec les conditions RÉELLES prévues avant de la simuler dans le bot :
  - gardien BTC exact du bot réel (entrée « état », sortie EMA, stop 12 ATR, limit 0,40 %, stop 0,80 % + 0,5 %) ;
  - or = PAXG chez Kraken : achat 0,40 %, pas de frais de garde ; historique long = or COMEX (Yahoo GC=F) ÷ EUR/USD ;
  - rééquilibrage = argent déplacé × 2 ordres (vente d'un côté, achat de l'autre) × 0,40 %.

Critères fixés AVANT de regarder (16 réglages du gardien, étude 2020-2023 et contrôle 2024 → 11/2026) :
  1. PROTECTION : la perte max du 50/50 est au moins 1/3 plus faible que celle du gardien seul, pour ≥ 75 % des réglages,
     sur les deux périodes ;
  2. RENDEMENT/RISQUE : Calmar (rendement annuel ÷ |perte max|) au moins égal à celui du gardien seul pour la majorité
     des réglages, sur les deux périodes ;
  3. RÉSISTANCE : si l'or refaisait sa baisse de 2012-2014 pendant la période de contrôle, le 50/50 ne doit pas perdre
     plus que le gardien seul (perte max).
Informations complémentaires : part d'or 30/40/50/60 %, sans rééquilibrage, rééquilibrage si l'écart dépasse 10 points ;
fidélité du PAXG/EUR Kraken à l'or COMEX en euros (12/2024 →).
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import time
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import data  # noqa: E402
import exp09_indicateurs_aegis as X  # noqa: E402
from exp08_taille_volatilite import calmar, md  # noqa: E402

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2026-11-30")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
FEE = 0.004


def yahoo(symbol: str) -> pd.Series:
    cache = os.path.join(HERE, "data", "yahoo", f"{symbol.replace('=', '_')}_1d.csv")
    if not os.path.exists(cache) or time.time() - os.path.getmtime(cache) > 7 * 86400:
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(symbol)}"
               f"?period1=946684800&period2={int(time.time())}&interval=1d")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.loads(r.read())["chart"]["result"][0]
        s = pd.Series(res["indicators"]["quote"][0]["close"],
                      index=pd.to_datetime(res["timestamp"], unit="s", utc=True).normalize())
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        s.to_frame("close").to_csv(cache)
    s = pd.read_csv(cache, index_col=0)["close"].dropna()
    s.index = pd.to_datetime(s.index, utc=True)
    s = s[s > 0]
    return s[~s.index.duplicated()].sort_index()


def gold_eur() -> pd.Series:
    g, fx = yahoo("GC=F"), yahoo("EURUSD=X")
    fx = fx.reindex(g.index.union(fx.index)).ffill().reindex(g.index)
    return (g / fx).dropna()


def kraken_paxg() -> pd.Series:
    with urllib.request.urlopen("https://api.kraken.com/0/public/OHLC?pair=PAXGEUR&interval=1440", timeout=30) as r:
        p = json.load(r)
    rows = p["result"][[k for k in p["result"] if k != "last"][0]][:-1]
    return pd.Series([float(x[4]) for x in rows], index=pd.to_datetime([int(x[0]) for x in rows], unit="s", utc=True))


def mix(eq_a: pd.Series, eq_g: pd.Series, w_gold: float, mode: str) -> pd.Series:
    """Portefeuille gardien (part 1 - w_gold) + or (part w_gold). mode : 'annuel', 'aucun', 'ecart10'."""
    a = (eq_a / eq_a.iloc[0]).to_numpy(); g = (eq_g / eq_g.iloc[0]).to_numpy(); idx = eq_a.index
    va, vg = 1 - w_gold, w_gold * (1 - FEE)  # achat initial de l'or
    out = np.empty(len(a)); la, lg = a[0], g[0]
    for i in range(len(a)):
        va *= a[i] / la; vg *= g[i] / lg; la, lg = a[i], g[i]
        tot = va + vg
        due = (mode == "annuel" and i > 0 and idx[i].year != idx[i - 1].year) or \
              (mode == "ecart10" and i > 0 and idx[i].month != idx[i - 1].month and abs(vg / tot - w_gold) > 0.10)
        if due:
            move = abs(vg - tot * w_gold)
            tot -= move * 2 * FEE
            va, vg = tot * (1 - w_gold), tot * w_gold
        out[i] = va + vg
    return pd.Series(out, index=idx)


def main():
    ge = gold_eur()
    d = data.load("1d", start=(2020, 1), sym="BTCEUR")
    gold = ge.reindex(ge.index.union(d.index)).ffill().reindex(d.index)
    rows, crit = [], {}
    variants = [("gardien seul (actuel)", None, None), ("50/50 rééquilibré chaque année (choisi)", 0.5, "annuel"),
                ("70/30 annuel", 0.3, "annuel"), ("60/40 annuel", 0.4, "annuel"), ("40/60 annuel", 0.6, "annuel"),
                ("50/50 sans rééquilibrage", 0.5, "aucun"), ("50/50 si écart > 10 points", 0.5, "ecart10")]
    eqA = {fs: X.simulate(d, *fs)[0] for fs in GRID}
    for pname, (a, b) in (("étude 2020-2023", IS), ("contrôle 2024-2026", OOS)):
        start = max(a, str(d.index[200].date()))  # dates en texte : pandas exige le même format aux deux bornes
        base = {fs: calmar(eqA[fs].loc[start:b]) for fs in GRID}
        for name, w, mode in variants:
            vals, prot, better = [], [], []
            for fs in GRID:
                ea = eqA[fs].loc[start:b]
                m = base[fs] if w is None else calmar(mix(ea, gold.loc[start:b], w, mode))
                vals.append(m)
                if w is not None:
                    prot.append(abs(m[1]) <= abs(base[fs][1]) * (2 / 3))
                    better.append(m[2] >= base[fs][2])
            v = np.array(vals, dtype=float)
            rows.append({"période": pname, "portefeuille": name,
                         "rendement annuel médian %": round(float(np.median(v[:, 0])), 1),
                         "perte max médiane %": round(float(np.median(v[:, 1])), 1),
                         "Calmar médian": round(float(np.median(v[:, 2])), 2),
                         "% réglages : perte max réduite d'1/3": "—" if w is None else int(round(100 * np.mean(prot))),
                         "% réglages : Calmar ≥ gardien": "—" if w is None else int(round(100 * np.mean(better)))})
            if w == 0.5 and mode == "annuel":
                crit[pname] = (np.mean(prot), np.mean(better))
    # 3. Test de résistance : l'or de 2012-2014 rejoué pendant la période de contrôle
    g_ctrl = gold.loc[OOS[0]:OOS[1]]
    bad = ge.loc["2012-01-01":].pct_change().dropna().iloc[: len(g_ctrl) - 1].to_numpy()
    g_stress = pd.Series(np.concatenate([[1.0], np.cumprod(1 + bad)]), index=g_ctrl.index)
    stress = []
    for fs in GRID:
        ea = eqA[fs].loc[OOS[0]:OOS[1]]
        stress.append((calmar(ea)[1], calmar(mix(ea, g_stress, 0.5, "annuel"))[1], calmar(mix(ea, g_stress, 0.5, "annuel"))[0]))
    S = np.array(stress)
    # Fidélité PAXG Kraken
    try:
        pk = kraken_paxg()
        ref = ge.reindex(ge.index.union(pk.index)).ffill().reindex(pk.index)
        r1, r2 = pk.pct_change().dropna(), ref.pct_change().dropna()
        j = r1.index.intersection(r2.index)
        yrs = (pk.index[-1] - pk.index[0]).days / 365.25
        fid = (f"PAXG/EUR Kraken du {pk.index[0]:%d/%m/%Y} au {pk.index[-1]:%d/%m/%Y} : {pk.iloc[-1]/pk.iloc[0]-1:+.1%} ; "
               f"or COMEX en euros sur la même période : {ref.iloc[-1]/ref.iloc[0]-1:+.1%} ; "
               f"corrélation des variations journalières : {np.corrcoef(r1[j], r2[j])[0,1]:.2f} ; "
               f"écart annuel moyen : {((pk.iloc[-1]/pk.iloc[0])/(ref.iloc[-1]/ref.iloc[0]))**(1/yrs)-1:+.2%}/an.")
    except Exception as e:  # réseau
        fid = f"non mesurée ({e.__class__.__name__})"
    c1 = all(crit[p][0] >= 0.75 for p in crit); c2 = all(crit[p][1] > 0.5 for p in crit)
    c3 = float(np.median(np.abs(S[:, 1]))) <= float(np.median(np.abs(S[:, 0])))
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 21 — Gardien + or 50/50, conditions réelles ({date.today().isoformat()})", "",
           "16 réglages du gardien ; or = PAXG (achat 0,40 %, pas de frais de garde), historique or COMEX en euros ;",
           "rééquilibrage = 2 ordres à 0,40 % sur la somme déplacée.", "",
           md(pd.DataFrame(rows)), "",
           "## Critères fixés avant", "",
           f"1. Perte max réduite d'au moins 1/3 (≥ 75 % des réglages, 2 périodes) : {'✅' if c1 else '❌'} "
           f"(étude {crit[list(crit)[0]][0]:.0%}, contrôle {crit[list(crit)[1]][0]:.0%})",
           f"2. Calmar ≥ gardien (majorité, 2 périodes) : {'✅' if c2 else '❌'} "
           f"(étude {crit[list(crit)[0]][1]:.0%}, contrôle {crit[list(crit)[1]][1]:.0%})",
           f"3. Résistance « or 2012-2014 » pendant le contrôle : perte max médiane 50/50 {np.median(S[:, 1]):.1f} % "
           f"contre gardien seul {np.median(S[:, 0]):.1f} % ; rendement annuel médian du 50/50 {np.median(S[:, 2]):.1f} % → {'✅' if c3 else '❌'}",
           "", "## Fidélité du PAXG Kraken à l'or", "", fid, ""]
    path = os.path.join(res_dir, "EXP21_gardien_or_5050.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
