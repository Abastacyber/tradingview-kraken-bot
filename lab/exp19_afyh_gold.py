"""
ORION THUNDER — EXP19 : le script « AFYH GOLD » du propriétaire rejoué sur l'historique de l'or (PAXG, 15 min et 1 h).

Critères fixés AVANT : docs/thunder/EXP19_CRITERES_AFYH_GOLD.md (13/12/2026). Règles copiées du script Pine du propriétaire.
Exécution prudente : signal à la clôture, entrée à l'ouverture suivante ; si une bougie touche stop et objectif, le stop passe d'abord.

Lancer : python lab/exp19_afyh_gold.py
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
from exp14_thunder_intraday import connors_rsi, ema, heikin_ashi  # noqa: E402

STUDY = ("2020-09-01", "2023-12-31")
CONTROL = ("2024-01-01", "2026-11-30")
COST = 0.000325      # 0,0225 % écart réel eToro + 0,01 % glissement, par aller-retour
NIGHT = 0.0002
RNG = np.random.default_rng(19)


def load(tf):
    base = data.load("15m", start=(2020, 8), end=(2026, 11), sym="PAXGUSDT")
    df = base if tf == "15m" else data.resample(base, "1h")
    wd, hr = df.index.dayofweek, df.index.hour
    df = df[~((wd == 5) | ((wd == 4) & (hr >= 21)) | ((wd == 6) & (hr < 22)))]
    return df[STUDY[0]:CONTROL[1]].dropna()


def bricks(df):
    c = df.close
    m = ema(c, 12) - ema(c, 26); s = ema(m, 9)
    macd_b = (m > s) & (m.shift(1) <= s.shift(1)); macd_s = (m < s) & (m.shift(1) >= s.shift(1))
    cr = connors_rsi(c, 3, 2, 100)
    crsi_b = (cr > 50) & (cr.shift(1) <= 50); crsi_s = (cr < 50) & (cr.shift(1) >= 50)
    mid = c.rolling(20).mean(); sd = c.rolling(20).std(ddof=0)
    bb_b = c > mid + 2 * sd; bb_s = c < mid - 2 * sd
    ho, hc = heikin_ashi(df)
    ha_b = hc > ho; ha_s = hc < ho
    L = (macd_b.astype(int) + crsi_b.astype(int) + bb_b.astype(int) + ha_b.astype(int)).to_numpy()
    S = (macd_s.astype(int) + crsi_s.astype(int) + bb_s.astype(int) + ha_s.astype(int)).to_numpy()
    pc = c.shift(1)
    tr = pd.concat([df.high - df.low, (df.high - pc).abs(), (df.low - pc).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / 14, adjust=False).mean().to_numpy()   # ta.atr = RMA
    return L, S, atr


def run(df, L, S, atr, need=2, sl_k=1.5, trail_k=1.0, use_tp=True, cooldown=1, cost=COST, night=NIGHT):
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    idx = df.index
    start = idx; t21 = start.normalize() + pd.Timedelta(hours=21)
    step = idx.to_series().diff().median()
    nightbar = np.asarray((start <= t21) & (start + step > t21))
    n = len(df); trades = []
    last_l = last_s = -10**9
    side = 0; pend = 0; e_px = R = sl = tp = 0.0; be = False; e_i = 0; nights = 0; worst = 0.0
    for i in range(1, n):
        if pend != 0:
            if side != 0:   # retournement : sortie à l'ouverture
                r = side * (o[i] / e_px - 1)
                trades.append((e_i, i, side, r, nights, worst))
            side = pend; pend = 0; e_px = o[i]; e_i = i; R = sl_k * atr[i - 1]
            sl = e_px - side * R; tp = e_px + side * 2 * R; be = False; nights = 0; worst = 0.0
        if side != 0:
            adv = (l[i] / e_px - 1) if side > 0 else -(h[i] / e_px - 1)
            worst = min(worst, adv)
            hit = (l[i] <= sl) if side > 0 else (h[i] >= sl)
            if hit:
                px = min(o[i], sl) if side > 0 else max(o[i], sl)
                trades.append((e_i, i, side, side * (px / e_px - 1), nights, worst)); side = 0
            elif use_tp and ((h[i] >= tp) if side > 0 else (l[i] <= tp)):
                px = max(o[i], tp) if side > 0 else min(o[i], tp)
                trades.append((e_i, i, side, side * (px / e_px - 1), nights, worst)); side = 0
            else:
                if nightbar[i]:
                    nights += 1
                if not be and side * (c[i] - e_px) >= R:
                    be = True; sl = e_px
                if be:
                    sl = max(sl, c[i] - trail_k * atr[i]) if side > 0 else min(sl, c[i] + trail_k * atr[i])
        # signaux à la clôture
        nl = L[i] >= need and i > last_l + cooldown
        ns = S[i] >= need and i > last_s + cooldown
        if nl and ns:
            nl, ns = L[i] > S[i], S[i] > L[i]
        if nl:
            last_l = i
        if ns:
            last_s = i
        want = 1 if nl else (-1 if ns else 0)
        if want != 0 and want != side and i + 1 < n:
            pend = want
    t = pd.DataFrame(trades, columns=["i0", "i1", "side", "gross", "nights", "worst"])
    t["net"] = t.gross - cost - t.nights * night
    t["time"] = idx[t.i0.to_numpy()]
    t["bars"] = t.i1 - t.i0
    return t


def equity(t, L=1):
    E = 100.0; out = []
    for r, w in zip(t.net.to_numpy(), t.worst.to_numpy()):
        if L * w <= -0.5:
            E *= 0.5
        else:
            E = max(E * (1 + L * r), 0.0)
        out.append(E)
    return pd.Series(out, index=t.time) if len(t) else pd.Series([100.0])


def summary(t):
    if not len(t):
        return {"trades": 0}
    eq = equity(t)
    w, l_ = t.net[t.net > 0].sum(), -t.net[t.net <= 0].sum()
    return {"trades": len(t), "total_%": eq.iloc[-1] - 100, "dd_%": ((eq / eq.cummax()) - 1).min() * 100,
            "pf": w / l_ if l_ > 0 else np.inf, "gagnants_%": (t.net > 0).mean() * 100,
            "brut_moy_%": t.gross.mean() * 100, "net_moy_%": t.net.mean() * 100,
            "duree_moy_bougies": t.bars.mean(), "achats_%": (t.side > 0).mean() * 100}


def random99(df, t, cost):
    c = df.close.to_numpy(); n = len(t); d = t.bars.to_numpy()
    sims = []
    for _ in range(1000):
        s = RNG.integers(0, len(c) - d.max() - 1, n)
        sd = RNG.choice([-1, 1], n)
        sims.append((sd * (c[s + d] / c[s] - 1)).mean() - cost)
    return np.percentile(sims, 99) * 100


def main():
    out = []
    for tf in ("15m", "1h"):
        df = load(tf); L, S, atr = bricks(df)
        print(f"{tf}: {len(df)} bougies", flush=True)
        for use_tp in (True, False):
            grid = []
            for need, slk, trk in itertools.product((1, 2, 3), (1.0, 1.5, 2.0), (0.5, 1.0, 1.5)):
                t = run(df, L, S, atr, need, slk, trk, use_tp)
                st, ct = t[t.time <= STUDY[1]], t[t.time >= CONTROL[0]]
                grid.append(((need, slk, trk), summary(st), summary(ct), t))
            plateau = np.mean([(g[1].get("total_%", -1) > 0) and (g[2].get("total_%", -1) > 0) for g in grid])
            base = [g for g in grid if g[0] == (2, 1.5, 1.0)][0]
            t = base[3]; ct = t[t.time >= CONTROL[0]]
            tp_ = run(df, L, S, atr, 2, 1.5, 1.0, use_tp, cost=2 * COST, night=2 * NIGHT)
            prud = summary(tp_[tp_.time >= CONTROL[0]])
            yrs = {y: summary(ct[ct.time.dt.year == y]).get("total_%", 0) for y in (2024, 2025, 2026)}
            thr = random99(df[CONTROL[0]:], ct, COST) if len(ct) > 30 else np.nan
            s = base[2]
            crit = {"C1": s["total_%"] > 0 and s["pf"] >= 1.2, "C2": prud["total_%"] > 0, "C3": s["trades"] >= 200,
                    "C4": s["brut_moy_%"] >= 2 * COST * 100, "C5": plateau >= 0.6,
                    "C6": sum(v > 0 for v in yrs.values()) >= 2, "C7": s["dd_%"] >= -20, "C8": s["net_moy_%"] > thr}
            lev = {f"L20_{p}": equity(x, 20).iloc[-1] for p, x in (("etude", t[t.time <= STUDY[1]]), ("controle", ct))}
            lev_dd = {f"L20_{p}_dd": ((lambda e: (e / e.cummax() - 1).min() * 100)(equity(x, 20)))
                      for p, x in (("etude", t[t.time <= STUDY[1]]), ("controle", ct))}
            row = {"tf": tf, "sortie": "TP2 ou stop" if use_tp else "stop suiveur seul",
                   **{f"etude_{k}": v for k, v in base[1].items()}, **{f"ctrl_{k}": v for k, v in s.items()},
                   "prudent_ctrl_%": prud["total_%"], "plateau_%": plateau * 100, **{f"an{y}_%": v for y, v in yrs.items()},
                   "hasard99_%": thr, **crit, "TOUS": all(crit.values()), **lev, **lev_dd}
            out.append(row)
            print({k: (round(v, 2) if isinstance(v, (float, np.floating)) else v) for k, v in row.items()}, flush=True)
    r = pd.DataFrame(out)
    r.to_csv(os.path.join(HERE, "results", "EXP19_afyh_gold.csv"), index=False)
    print("\nVariantes qui passent tous les critères :", int(r.TOUS.sum()))


if __name__ == "__main__":
    main()
