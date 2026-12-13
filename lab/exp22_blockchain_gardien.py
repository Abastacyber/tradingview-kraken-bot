"""
EXPÉRIENCE 22 — Données de la blockchain (Coin Metrics) comme filtres du GARDIEN (BTC).

Critère fixé AVANT : docs/thunder/EXP22_CRITERES_BLOCKCHAIN_GARDIEN.md (13/12/2026).
F1 veto euphorie (MVRV > q90 étude) · F2 achat en capitulation (MVRV < 1) · F3 mineurs sains (Hash Ribbons) ·
F4 accumulation (bitcoins sur les plateformes en baisse sur 30 j). Gardien = simulateur d'EXP09 (réglages réels).

Lancer : python lab/exp22_blockchain_gardien.py
"""
from __future__ import annotations

import itertools
import json
import os
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data  # noqa: E402
import exp09_indicateurs_aegis as X  # noqa: E402
from exp08_taille_volatilite import calmar  # noqa: E402

GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
SETS = {"BTC/EUR 2020-2026 (test principal)": (("2020-01-01", "2023-12-31"), ("2024-01-01", "2026-11-30")),
        "BTC/USD 2013-2026 (vérification longue)": (("2013-01-01", "2019-12-31"), ("2020-01-01", "2026-11-30"))}


def coinmetrics():
    cache = os.path.join(HERE, "data", "coinmetrics", "btc_1d.csv")
    if not os.path.exists(cache) or time.time() - os.path.getmtime(cache) > 86400:
        url = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc"
               "&metrics=CapMVRVCur,HashRate,PriceUSD,SplyExNtv&frequency=1d&start_time=2010-07-18&page_size=10000")
        with urllib.request.urlopen(url, timeout=120) as r:
            rows = json.loads(r.read())["data"]
        df = pd.DataFrame(rows)
        df.index = pd.to_datetime(df.pop("time")).dt.tz_convert("UTC").dt.normalize()
        df = df[["CapMVRVCur", "HashRate", "PriceUSD", "SplyExNtv"]].apply(pd.to_numeric, errors="coerce")
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        df.to_csv(cache)
    return pd.read_csv(cache, index_col=0, parse_dates=True)


def sim_force(d, fast, slow, force):
    """Gardien (logique X.simulate) + achat forcé tant que `force` est vrai ; la sortie EMA est ignorée pendant `force`."""
    f, s, t = X.S.ema(d.close, fast), X.S.ema(d.close, slow), X.S.ema(d.close, 200)
    ok = ((f > s) & (d.close > t)).to_numpy() | force
    out = (f < s).to_numpy() & ~force
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = X.atr(d).to_numpy()
    eq = np.empty(len(d)); cash, qty, ext, stop, in_pos, pending = 1.0, 0.0, 0.0, 0.0, False, 0
    for i in range(len(d)):
        if pending == 1 and not in_pos:
            qty = cash * (1 - X.FEE) / o[i]; in_pos, ext, stop = True, h[i], o[i] - X.STOP_K * a[i - 1]
        elif pending == 2 and in_pos:
            cash = qty * o[i] * (1 - X.FEE); in_pos, qty = False, 0.0
        pending = 0
        if in_pos and l[i] <= stop:
            cash = qty * min(o[i], stop) * (1 - X.STOP_SLIP) * (1 - X.STOP_FEE); in_pos, qty = False, 0.0
        if in_pos:
            ext = max(ext, h[i]); stop = max(stop, ext - X.STOP_K * a[i])
            if out[i]:
                pending = 2
        elif i >= 200 and ok[i]:
            pending = 1
        eq[i] = qty * c[i] * (1 - X.FEE) if in_pos else cash
    return pd.Series(eq, index=d.index)


def filters(d, cm, study):
    m = cm.CapMVRVCur.reindex(d.index.normalize()).ffill(); m.index = d.index
    hr = cm.HashRate.reindex(d.index.normalize()).ffill(); hr.index = d.index
    ex = cm.SplyExNtv.reindex(d.index.normalize()).ffill(); ex.index = d.index
    q90 = m.loc[study[0]:study[1]].quantile(0.9)
    return {"F1 veto euphorie (MVRV > q90)": ("extra", m <= q90),
            "F2 achat en capitulation (MVRV < 1)": ("force", (m < 1).to_numpy()),
            "F3 mineurs sains (Hash Ribbons)": ("extra", hr.rolling(30).mean() > hr.rolling(60).mean()),
            "F4 accumulation (plateformes en baisse 30 j)": ("extra", ex.diff(30) < 0)}, q90


def main():
    cm = coinmetrics()
    out = []
    for set_name, (S_, C_) in SETS.items():
        if set_name.startswith("BTC/EUR"):
            d = data.load("1d", start=(2020, 1), end=(2026, 11), sym="BTCEUR")
        else:
            px = cm.PriceUSD.dropna()["2012-01-01":"2026-11-30"]
            d = pd.DataFrame({"open": px.shift(1).fillna(px), "high": px, "low": px, "close": px, "volume": 1.0})
            d.index = d.index.tz_localize("UTC") if d.index.tz is None else d.index
        cm2 = cm.copy(); cm2.index = cm2.index.tz_localize("UTC") if cm2.index.tz is None else cm2.index
        fl, q90 = filters(d, cm2, S_)
        print(f"\n{set_name} — MVRV q90 étude = {q90:.2f}")
        base = {(fs, sl): X.simulate(d, fs, sl)[0] for fs, sl in GRID}
        for fname, (kind, flt) in fl.items():
            wins = []; meds = {"etude": [], "controle": [], "etude_ref": [], "controle_ref": []}
            for fs, sl in GRID:
                eq = X.simulate(d, fs, sl, extra=flt)[0] if kind == "extra" else sim_force(d, fs, sl, flt)
                ok = True
                for p, (a, b) in (("etude", S_), ("controle", C_)):
                    c1, c2 = calmar(base[(fs, sl)].loc[a:b]), calmar(eq.loc[a:b])
                    meds[p].append(c2[0]); meds[f"{p}_ref"].append(c1[0])
                    ok = ok and c2[2] > c1[2]
                    if (fs, sl) == (20, 50):
                        out.append({"jeu": set_name, "variante": fname, "periode": p, "gardien_%an": c1[0], "gardien_dd": c1[1],
                                    "variante_%an": c2[0], "variante_dd": c2[1]})
                wins.append(ok)
            share = np.mean(wins) * 100
            verdict = "ACCEPTÉ" if share > 50 else "REJETÉ"
            print(f"  {fname}: {share:.0f} % des réglages meilleurs (étude ET contrôle) → {verdict} | médiane %/an "
                  f"étude {np.median(meds['etude_ref']):.1f}→{np.median(meds['etude']):.1f}, "
                  f"contrôle {np.median(meds['controle_ref']):.1f}→{np.median(meds['controle']):.1f}", flush=True)
            out.append({"jeu": set_name, "variante": fname, "periode": "VERDICT", "part_reglages_%": share, "verdict": verdict})
    r = pd.DataFrame(out)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    r.to_csv(os.path.join(HERE, "results", "EXP22_blockchain.csv"), index=False)
    pd.set_option("display.width", 220)
    print(r[r.periode != "VERDICT"].round(1).to_string(index=False))
    print(f"\nMVRV au {cm.CapMVRVCur.dropna().index[-1].date()} : {cm.CapMVRVCur.dropna().iloc[-1]:.2f}")


if __name__ == "__main__":
    main()
