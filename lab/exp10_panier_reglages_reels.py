"""
EXPÉRIENCE 10 — Panier BTC + ETH + BNB avec les réglages EXACTS du gardien réel.

EXP05 (20/11) avait testé la diversification AVANT le stop 12 ATR et sans le détail des ordres réels.
On refait le test avec la configuration réelle : entrée « état », sortie EMA rapide < lente, stop suiveur 12 ATR
(immédiat 0,80 % + 0,5 % de glissement), ordres limit 0,40 %. Chaque crypto a sa propre sous-enveloppe à parts égales,
SANS rééquilibrage (c'est ce que ferait le bot : trois gardiens indépendants). Glissement supplémentaire de 0,3 % sur
BNB (marché 150 fois moins liquide que BTC sur Kraken).

Hypothèse fixée AVANT : le panier BTC+ETH+BNB bat BTC seul en Calmar (rendement annuel ÷ |perte max|), sur l'étude
2020-2023 ET le contrôle 2024-2026, pour la majorité des 16 réglages. Variantes affichées pour information : BTC+ETH, BTC+BNB.
"""
from __future__ import annotations

import itertools
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import data  # noqa: E402
import exp09_indicateurs_aegis as X  # noqa: E402
from exp08_taille_volatilite import calmar, md  # noqa: E402

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2100-01-01")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
BASKETS = {"BTC seul": ["BTC"], "BTC + ETH": ["BTC", "ETH"], "BTC + BNB": ["BTC", "BNB"],
           "BTC + ETH + BNB": ["BTC", "ETH", "BNB"]}
EXTRA_SLIP = {"BTC": 0.0, "ETH": 0.0, "BNB": 0.003}


def sim_asset(d, fast, slow, asset):
    """Gardien réel sur une crypto (simulateur d'EXP09), avec glissement supplémentaire éventuel."""
    old = X.FEE
    X.FEE = old + EXTRA_SLIP[asset]  # le glissement s'ajoute au coût de chaque ordre limit
    try:
        eq, entries = X.simulate(d, fast, slow)
    finally:
        X.FEE = old
    return eq, entries


def main():
    daily = {k: data.load("1d", start=(2020, 1), sym=f"{k}EUR") for k in ("BTC", "ETH", "BNB")}
    idx = daily["BTC"].index.intersection(daily["ETH"].index).intersection(daily["BNB"].index)
    daily = {k: v.loc[idx] for k, v in daily.items()}
    rows, yearly = [], {}
    for pname, (a, b) in (("étude 2020-2023", IS), ("contrôle 2024-2026", OOS)):
        res = {k: [] for k in BASKETS}
        for fast, slow in GRID:
            eqs = {k: sim_asset(d, fast, slow, k)[0].loc[a:b] for k, d in daily.items()}
            for bname, members in BASKETS.items():
                port = pd.concat([eqs[m] / eqs[m].iloc[0] for m in members], axis=1).mean(axis=1)
                res[bname].append(calmar(port))
                if (fast, slow) == (20, 50) and pname.startswith("contrôle"):
                    yearly[bname] = port
        base = np.array(res["BTC seul"], dtype=float)
        for bname, vals in res.items():
            v = np.array(vals, dtype=float)
            rows.append({"période": pname, "portefeuille": bname,
                         "rendement annuel médian %": round(float(np.median(v[:, 0])), 1),
                         "perte max médiane %": round(float(np.median(v[:, 1])), 1),
                         "Calmar médian": round(float(np.median(v[:, 2])), 2),
                         "% réglages > BTC seul": "—" if bname == "BTC seul" else int(round(100 * np.mean(v[:, 2] > base[:, 2])))})
    ytab = []
    for bname, port in yearly.items():
        y = port.resample("YE").last()
        y0 = pd.concat([pd.Series([port.iloc[0]], index=[y.index[0]]), y.iloc[:-1]]).values
        row = {"portefeuille (réglage 20/50)": bname}
        row.update({str(ix.year): f"{(v / p - 1) * 100:+.0f} %" for ix, v, p in zip(y.index, y.values, y0)})
        ytab.append(row)
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 10 — Panier BTC + ETH + BNB, réglages du gardien réel ({date.today().isoformat()})", "",
           f"Période commune : {idx[0]:%d/%m/%Y} → {idx[-1]:%d/%m/%Y}. Sous-enveloppes égales, sans rééquilibrage.",
           "Stop 12 ATR, ordres limit 0,40 % (+0,3 % de glissement sur BNB), 16 réglages voisins.", "",
           md(pd.DataFrame(rows)), "", "## Année par année (contrôle, réglage 20/50 du gardien réel)", "",
           md(pd.DataFrame(ytab)), ""]
    path = os.path.join(res_dir, "EXP10_panier_reglages_reels.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
