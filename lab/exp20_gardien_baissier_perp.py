"""
EXPÉRIENCE 20 — « Gardien baissier » sur perpétuels : EXP07 refait avec les coûts des perpétuels Kraken Derivatives EU.

Critère fixé AVANT : docs/thunder/EXP20_CRITERES_GARDIEN_BAISSIER_PERP.md (13/12/2026).
Côté acheteur = gardien actuel (comptant, limit 0,40 %, stop 0,80 % + 0,5 %). Côté vendeur = perpétuel à levier 1 :
maker 0,02 %, stop taker 0,05 % + 0,5 %, funding reçu/payé chaque jour (archives Binance ; prudent = moitié ; sévère = zéro).

Lancer : python lab/exp20_gardien_baissier_perp.py
"""
from __future__ import annotations

import itertools
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data  # noqa: E402
import data_funding  # noqa: E402
import strategies as S  # noqa: E402
from exp07_gardien_baissier import atr, md, stats  # noqa: E402

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2026-11-30")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
L_FEE, L_STOP_FEE, STOP_SLIP, K = 0.004, 0.008, 0.005, 12.0
SCEN = {"base": dict(s_fee=0.0002, s_stop=0.0005, fund_mult=1.0),
        "prudent": dict(s_fee=0.0004, s_stop=0.001, fund_mult=0.5),
        "severe": dict(s_fee=0.0004, s_stop=0.001, fund_mult=0.0)}


def simulate(d, fund, fast, slow, allow_short, s_fee, s_stop, fund_mult):
    f, s, t = S.ema(d.close, fast), S.ema(d.close, slow), S.ema(d.close, 200)
    long_ok = ((f > s) & (d.close > t)).to_numpy(); long_exit = (f < s).to_numpy()
    short_ok = ((f < s) & (d.close < t)).to_numpy() if allow_short else np.zeros(len(d), bool)
    short_exit = (f > s).to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr(d).to_numpy(); fr = fund.to_numpy() * fund_mult
    eq = np.empty(len(d)); cash = 1.0; side = 0; qty = px_in = ext = stop = carry = 0.0; pending = 0; n_short = 0
    for i in range(len(d)):
        if i > 0 and pending:
            if pending == 2 and side == 1:
                cash = qty * o[i] * (1 - L_FEE); side = 0
            elif pending == 2 and side == -1:
                cash = cash + qty * (px_in - o[i]) - qty * o[i] * s_fee + carry; side = 0
            elif pending == 1 and side == 0:
                qty = cash * (1 - L_FEE) / o[i]; side, ext, stop = 1, h[i], o[i] - K * a[i - 1]
            elif pending == -1 and side == 0:
                qty = cash / o[i]; cash -= cash * s_fee; px_in = o[i]; carry = 0.0
                side, ext, stop = -1, l[i], o[i] + K * a[i - 1]; n_short += 1
            pending = 0
        if side == 1 and l[i] <= stop:
            cash = qty * min(o[i], stop) * (1 - STOP_SLIP) * (1 - L_STOP_FEE); side = 0
        elif side == -1 and h[i] >= stop:
            pb = max(o[i], stop) * (1 + STOP_SLIP)
            cash = cash + qty * (px_in - pb) - qty * pb * s_stop + carry; side = 0
        if side == -1:
            carry += fr[i] * qty * c[i]          # funding positif = le vendeur reçoit
        if side == 1:
            ext = max(ext, h[i]); stop = max(stop, ext - K * a[i])
            if long_exit[i]:
                pending = 2
        elif side == -1:
            ext = min(ext, l[i]); stop = min(stop, ext + K * a[i])
            if short_exit[i]:
                pending = 2
        elif i >= 200:
            pending = 1 if long_ok[i] else (-1 if short_ok[i] else 0)
        eq[i] = (qty * c[i] * (1 - L_FEE) if side == 1 else cash + qty * (px_in - c[i]) + carry if side == -1 else cash)
        if eq[i] <= 0:
            eq[i:] = 0.0
            break
    return pd.Series(eq, index=d.index), n_short


def main():
    rows, verdict = [], {}
    for asset in ("BTC", "ETH"):
        d = data.load("1d", start=(2020, 1), end=(2026, 11), sym=f"{asset}EUR")
        fund = data_funding.load(f"{asset}USDT", start=(2020, 1), end=(2026, 11)).reindex(d.index.normalize()).fillna(0.0)
        fund.index = d.index
        for scen, kw in SCEN.items():
            better = []
            for fast, slow in GRID:
                g, _ = simulate(d, fund, fast, slow, False, **kw)
                gb, ns = simulate(d, fund, fast, slow, True, **kw)
                ok = True; rec = {"actif": asset, "scenario": scen, "rapide": fast, "lente": slow, "ventes": ns}
                for per, (a_, b_) in (("etude", IS), ("controle", OOS)):
                    s1, s2 = stats(g.loc[a_:b_]), stats(gb.loc[a_:b_])
                    rec.update({f"{per}_gardien_%": s1[0], f"{per}_gardien_dd": s1[1], f"{per}_gardien_ratio": s1[2],
                                f"{per}_baissier_%": s2[0], f"{per}_baissier_dd": s2[1], f"{per}_baissier_ratio": s2[2]})
                    ok = ok and (s2[2] > s1[2])
                for y in range(2020, 2027):
                    rec[f"y{y}_gardien"] = stats(g.loc[str(y)])[0]; rec[f"y{y}_baissier"] = stats(gb.loc[str(y)])[0]
                rec["meilleur"] = ok; better.append(ok); rows.append(rec)
            verdict[(asset, scen)] = np.mean(better) * 100
            print(f"{asset} {scen}: réglages améliorés {verdict[(asset, scen)]:.0f} %", flush=True)
    r = pd.DataFrame(rows)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    r.to_csv(os.path.join(HERE, "results", "EXP20_reglages.csv"), index=False)
    for asset in ("BTC", "ETH"):
        x = r[(r.actif == asset) & (r.scenario == "base")]
        cols = ["etude_gardien_%", "etude_gardien_dd", "etude_baissier_%", "etude_baissier_dd",
                "controle_gardien_%", "controle_gardien_dd", "controle_baissier_%", "controle_baissier_dd"]
        print(asset, "médianes (base) :", x[cols].median().round(1).to_dict())
        ref = x[(x.rapide == 20) & (x.lente == 50)].iloc[0]
        print(asset, "20/50 par année (gardien → avec baissier) :",
              {y: f"{ref[f'y{y}_gardien']:.0f} → {ref[f'y{y}_baissier']:.0f}" for y in range(2020, 2027)})
    passe = all(verdict[(a, "base")] > 50 for a in ("BTC", "ETH"))
    print("\nCritère (majorité des réglages, BTC ET ETH, coût de base) :", "ACCEPTÉ" if passe else "REJETÉ")


if __name__ == "__main__":
    main()
