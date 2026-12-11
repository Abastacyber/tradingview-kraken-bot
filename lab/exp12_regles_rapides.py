"""
EXPÉRIENCE 12 — Règles plus rapides (famille EMA10/30) : plus de trades, aussi solides que le gardien ?

Contexte : l'analyse du 30/11 a montré qu'EMA10/30 + EMA200 faisait mieux que le gardien sur 2024-2026, mais c'était
UN réglage vu après coup. Ici on teste toute la FAMILLE (16 réglages voisins), avec et sans filtre EMA200, contre la
famille du gardien actuel, avec les réglages réels (entrée « état », sortie EMA rapide < lente, stop 12 ATR, limit 0,40 %).

Familles comparées (16 réglages chacune) :
  - GARDIEN   : rapide 10/15/20/30 × lente 40/50/75/100, + filtre EMA200   (famille du bot réel, réglage 20/50)
  - RAPIDE    : rapide 7/10/12/15  × lente 25/30/35/40,  + filtre EMA200
  - RAPIDE SANS FILTRE : mêmes réglages, sans EMA200

Critère fixé AVANT : la famille RAPIDE est adoptable si (1) ≥ 75 % de ses réglages sont gagnants sur l'étude ET le contrôle,
sur BTC ET ETH, et (2) son Calmar médian (rendement annuel ÷ |perte max|) est au moins égal à celui de la famille GARDIEN
sur l'étude ET le contrôle, sur BTC ET ETH. On mesure aussi le nombre d'achats par an et la durée moyenne des trades.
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
import strategies as S  # noqa: E402
from exp08_taille_volatilite import atr, calmar, md  # noqa: E402

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2100-01-01")
FAMILIES = {
    "GARDIEN (actuel, famille 20/50)": (list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100))), 200),
    "RAPIDE (famille 10/30) + EMA200": (list(itertools.product((7, 10, 12, 15), (25, 30, 35, 40))), 200),
    "RAPIDE sans filtre EMA200": (list(itertools.product((7, 10, 12, 15), (25, 30, 35, 40))), None),
}
FEE, STOP_FEE, STOP_SLIP, K = 0.004, 0.008, 0.005, 12.0


def simulate(d, fast, slow, trend):
    f, s = S.ema(d.close, fast), S.ema(d.close, slow)
    ok = (f > s) & (d.close > S.ema(d.close, trend)) if trend else (f > s)
    ok, out = ok.to_numpy(), (f < s).to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr(d).to_numpy()
    eq = np.empty(len(d))
    cash, qty, ext, stop, inp, pend, t_in = 1.0, 0.0, 0.0, 0.0, False, 0, None
    trades = []  # (date d'entrée, durée en jours, rendement net)
    for i in range(len(d)):
        if pend == 1 and not inp:
            qty = cash * (1 - FEE) / o[i]; inp, ext, stop = True, h[i], o[i] - K * a[i - 1]; cin, t_in = cash, i
        elif pend == 2 and inp:
            cash = qty * o[i] * (1 - FEE); inp = False; trades.append((d.index[t_in], i - t_in, cash / cin - 1))
        pend = 0
        if inp and l[i] <= stop:
            cash = qty * min(o[i], stop) * (1 - STOP_SLIP) * (1 - STOP_FEE); inp = False
            trades.append((d.index[t_in], i - t_in, cash / cin - 1))
        if inp:
            ext = max(ext, h[i]); stop = max(stop, ext - K * a[i])
            if out[i]:
                pend = 2
        elif i >= 200 and ok[i]:
            pend = 1
        eq[i] = qty * c[i] * (1 - FEE) if inp else cash
    return pd.Series(eq, index=d.index), trades


def main():
    rows = []
    for asset in ("BTC", "ETH"):
        d = data.load("1d", start=(2020, 1), sym=f"{asset}EUR")
        for fam, (grid, trend) in FAMILIES.items():
            for pname, (a, b) in (("étude 2020-2023", IS), ("contrôle 2024-2026", OOS)):
                cal, tot, n, dur, win = [], [], [], [], []
                for fast, slow in grid:
                    eq, tr = simulate(d, fast, slow, trend)
                    e = eq.loc[a:b]
                    cal.append(calmar(e))
                    tot.append((e.iloc[-1] / e.iloc[0] - 1) * 100)
                    tr_p = [t for t in tr if a <= str(t[0].date()) <= b]
                    years = (e.index[-1] - e.index[0]).days / 365.25
                    n.append(len(tr_p) / years)
                    dur += [t[1] for t in tr_p]
                    win += [t[2] > 0 for t in tr_p]
                C = np.array(cal, dtype=float)
                rows.append({"marché": asset, "famille": fam, "période": pname,
                             "% réglages gagnants": int(round(100 * np.mean(np.array(tot) > 0))),
                             "rendement annuel médian %": round(float(np.median(C[:, 0])), 1),
                             "perte max médiane %": round(float(np.median(C[:, 1])), 1),
                             "Calmar médian": round(float(np.median(C[:, 2])), 2),
                             "achats / an": round(float(np.median(n)), 1),
                             "durée moyenne d'un trade (jours)": round(float(np.mean(dur)), 0) if dur else "—",
                             "trades gagnants": f"{100 * np.mean(win):.0f} %" if win else "—"})
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 12 — Règles plus rapides, famille EMA10/30 ({date.today().isoformat()})", "",
           "Réglages du gardien réel (entrée « état », sortie EMA, stop 12 ATR, limit 0,40 %). Médianes sur 16 réglages par famille.", "",
           md(pd.DataFrame(rows)), ""]
    path = os.path.join(res_dir, "EXP12_regles_rapides.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
