"""
ORION THUNDER — EXP14 : stratégies intraday sur perpétuels BTC / ETH (Kraken Derivatives EU).

Critères fixés AVANT les tests : docs/thunder/PHASE1_CRITERES.md (12/12/2026).

Simulation (prudente, sans regard vers le futur) :
- Signal calculé à la CLÔTURE d'une bougie, position prise à l'OUVERTURE de la suivante.
- Rendement d'une bougie = ouverture suivante / ouverture - 1 (open-to-open).
- Position -1 (vente à découvert), 0, +1. Levier 1. Une seule position à la fois.
- Day trading : toute position est fermée à 00:00 UTC (pas de position gardée d'un jour sur l'autre).
- Coûts par ordre : frais taker 0,05 % + glissement 0,02 % = 0,07 % (base, 0,14 % l'aller-retour) ;
  prudent = 0,14 % par ordre (0,28 % l'aller-retour). Funding réel (Binance, BTCUSDT/ETHUSDT) payé par les
  acheteurs s'il est positif, reçu par les vendeurs (et inversement), au prorata du temps détenu.
- Étude 2020-2023 (choix du réglage) · contrôle 2024 → 11/2026 (jugement).

Lancer : python lab/exp14_thunder_intraday.py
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

COST_BASE = 0.0007     # par ordre (taker 0,05 % + glissement 0,02 %)
COST_PRUDENT = 0.0014
STUDY = ("2020-01-01", "2023-12-31")
CONTROL = ("2024-01-01", "2026-11-30")
TFS = {"5m": 5, "15m": 15, "1h": 60}
ASSETS = ["BTCUSDT", "ETHUSDT"]
RNG = np.random.default_rng(14)


# ---------------------------------------------------------------- indicateurs
def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def rsi(s, n):
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def _streak(c):
    d = np.sign(c.diff().fillna(0)).to_numpy()
    st = np.zeros(len(d))
    for i in range(1, len(d)):
        if d[i] > 0:
            st[i] = st[i - 1] + 1 if st[i - 1] > 0 else 1
        elif d[i] < 0:
            st[i] = st[i - 1] - 1 if st[i - 1] < 0 else -1
    return pd.Series(st, index=c.index)


def _pct_rank(x, n=100):
    """Rang (en %) du rendement du jour parmi les n précédents (vectorisé)."""
    v = x.to_numpy(); out = np.full(len(v), np.nan)
    from numpy.lib.stride_tricks import sliding_window_view
    w = sliding_window_view(v, n + 1)
    out[n:] = (w[:, :-1] < w[:, -1:]).mean(axis=1) * 100
    return pd.Series(out, index=x.index)


def connors_rsi(c, n_rsi=3, n_streak=2, n_rank=100, cache=None):
    cache = {} if cache is None else cache
    if "streak_rank" not in cache:
        cache["streak_rank"] = (rsi(_streak(c), n_streak), _pct_rank(c.pct_change(), n_rank))
    rs, rk = cache["streak_rank"]
    return (rsi(c, n_rsi) + rs + rk) / 3


def heikin_ashi(df):
    hc = (df.open + df.high + df.low + df.close) / 4
    ho = np.empty(len(df)); o = df.open.to_numpy(); cc = hc.to_numpy()
    ho[0] = (o[0] + df.close.iloc[0]) / 2
    for i in range(1, len(df)):
        ho[i] = (ho[i - 1] + cc[i - 1]) / 2
    return pd.Series(ho, index=df.index), hc


def daily_vwap(df):
    day = df.index.floor("1D")
    tp = (df.high + df.low + df.close) / 3
    pv = (tp * df.volume).groupby(day).cumsum()
    v = df.volume.groupby(day).cumsum()
    return pv / v.replace(0, np.nan)


# ---------------------------------------------------------------- outils position
def state(entry, exit_):
    """1 entre une entrée et une sortie (vectorisé). La sortie l'emporte si les deux tombent ensemble."""
    s = pd.Series(np.nan, index=entry.index)
    s[entry.fillna(False).to_numpy(bool)] = 1.0
    s[exit_.fillna(False).to_numpy(bool)] = 0.0
    return s.ffill().fillna(0.0)


def combine(long_s, short_s, mode):
    if mode == "long":
        return long_s
    p = long_s - short_s
    return p.clip(-1, 1)


# ---------------------------------------------------------------- stratégies (liste fermée)
def strat_heikin(df, ctx, mode, ema_n, k):
    ho, hc = ctx.setdefault("ha", heikin_ashi(df))
    green = (hc > ho).astype(int); red = (hc < ho).astype(int)
    g = green.rolling(k).sum() == k; r = red.rolling(k).sum() == k
    e = ema(df.close, ema_n)
    up, dn = df.close > e, df.close < e
    return combine(state(g & up, red.astype(bool) | ~up), state(r & dn, green.astype(bool) | ~dn), mode)


def strat_macd(df, ctx, mode, fast, slow, sig):
    m = ema(df.close, fast) - ema(df.close, slow)
    sg = ema(m, sig)
    return combine((m > sg).astype(float), (m < sg).astype(float), mode)


def strat_crsi(df, ctx, mode, lo, n_rsi):
    key = ("crsi", n_rsi)
    if key not in ctx:
        ctx[key] = connors_rsi(df.close, n_rsi=n_rsi, cache=ctx)
    c = ctx[key]
    return combine(state(c < lo, c > 50), state(c > 100 - lo, c < 50), mode)


def strat_bb_revert(df, ctx, mode, n, k):
    m = df.close.rolling(n).mean(); sd = df.close.rolling(n).std()
    return combine(state(df.close < m - k * sd, df.close >= m), state(df.close > m + k * sd, df.close <= m), mode)


def strat_bb_break(df, ctx, mode, n, k):
    m = df.close.rolling(n).mean(); sd = df.close.rolling(n).std()
    return combine(state(df.close > m + k * sd, df.close <= m), state(df.close < m - k * sd, df.close >= m), mode)


def strat_orb(df, ctx, mode, session, range_min):
    """Cassure du range des `range_min` premières minutes de la séance (heure locale, changement d'heure inclus)."""
    tz, start = {"london": ("Europe/London", 8 * 60), "newyork": ("America/New_York", 9 * 60 + 30)}[session]
    loc = df.index.tz_convert(tz)
    mins = loc.hour * 60 + loc.minute
    day = df.index.floor("1D")
    in_rng = (mins >= start) & (mins < start + range_min)
    hi = df.high.where(in_rng).groupby(day).cummax().groupby(day).ffill()
    lo = df.low.where(in_rng).groupby(day).cummin().groupby(day).ffill()
    after = pd.Series(mins >= start + range_min, index=df.index)
    first_long = (df.close > hi) & after
    first_short = (df.close < lo) & after
    # position gardée jusqu'à la fin de journée ou le retour au milieu du range (nouvelle entrée possible ensuite)
    mid = (hi + lo) / 2
    return combine(state(first_long, df.close < mid), state(first_short, df.close > mid), mode)


def strat_vwap_trend(df, ctx, mode, band):
    v = ctx.setdefault("vwap", daily_vwap(df))
    return combine(state(df.close > v * (1 + band), df.close < v), state(df.close < v * (1 - band), df.close > v), mode)


def strat_vwap_revert(df, ctx, mode, band):
    v = ctx.setdefault("vwap", daily_vwap(df))
    return combine(state(df.close < v * (1 - band), df.close >= v), state(df.close > v * (1 + band), df.close <= v), mode)


def strat_momentum(df, ctx, mode, n, thr):
    r = df.close / df.close.shift(n) - 1
    return combine(state(r > thr, r <= 0), state(r < -thr, r >= 0), mode)


GRIDS = {
    "heikin_ashi": (strat_heikin, {"ema_n": [100, 200, 300], "k": [1, 2, 3]}),
    "macd": (strat_macd, {"fast": [8, 12, 16], "slow": [21, 26, 34], "sig": [7, 9, 12]}),
    "connors_rsi": (strat_crsi, {"lo": [5, 10, 15, 20], "n_rsi": [2, 3, 4]}),
    "bollinger_retour": (strat_bb_revert, {"n": [15, 20, 30], "k": [1.5, 2.0, 2.5]}),
    "bollinger_cassure": (strat_bb_break, {"n": [15, 20, 30], "k": [1.5, 2.0, 2.5]}),
    "cassure_ouverture": (strat_orb, {"session": ["london", "newyork"], "range_min": [30, 60, 120]}),
    "vwap_tendance": (strat_vwap_trend, {"band": [0.0, 0.002, 0.005]}),
    "vwap_retour": (strat_vwap_revert, {"band": [0.003, 0.005, 0.01]}),
    "momentum": (strat_momentum, {"n": [6, 12, 24, 48], "thr": [0.0, 0.002, 0.005]}),
}


# ---------------------------------------------------------------- simulation
def simulate(df, sig, funding_bar, cost):
    """Renvoie (rendements nets par bougie, trades DataFrame)."""
    day = df.index.floor("1D")
    last_of_day = pd.Series(day, index=df.index).shift(-1) != day
    sig = sig.where(~last_of_day.to_numpy(), 0.0)   # fermeture forcée en fin de journée
    p = sig.shift(1).fillna(0.0).to_numpy()
    r = (df.open.shift(-1) / df.open - 1).fillna(0.0).to_numpy()
    f = funding_bar.to_numpy()
    dp = np.abs(np.diff(np.concatenate([[0.0], p])))
    gross_bar = p * r - p * f
    net = gross_bar - cost * dp
    # trades = suites de bougies de même position non nulle
    change = np.concatenate([[True], p[1:] != p[:-1]])
    tid = np.cumsum(change)
    mask = p != 0
    if not mask.any():
        return pd.Series(net, index=df.index), pd.DataFrame({"start": pd.Series(dtype=int), "bars": pd.Series(dtype=int), "side": pd.Series(dtype=float), "gross": pd.Series(dtype=float), "net": pd.Series(dtype=float), "time": pd.Series(dtype="datetime64[ns, UTC]")})
    g = pd.DataFrame({"tid": tid[mask], "gross": gross_bar[mask], "i": np.arange(len(p))[mask], "side": p[mask]})
    t = g.groupby("tid").agg(start=("i", "first"), bars=("i", "size"), side=("side", "first"), gross=("gross", "sum"))
    t["net"] = t["gross"] - 2 * cost
    t["time"] = df.index[t["start"].to_numpy()]
    return pd.Series(net, index=df.index), t.reset_index(drop=True)


def stats(net_bar, trades):
    eq = (1 + net_bar).cumprod()
    out = {"trades": len(trades), "total_%": (eq.iloc[-1] - 1) * 100 if len(eq) else 0.0,
           "max_dd_%": ((eq / eq.cummax() - 1).min()) * 100 if len(eq) else 0.0}
    if len(trades):
        n = trades["net"].to_numpy()
        w, l_ = n[n > 0].sum(), -n[n <= 0].sum()
        out.update({"pf": w / l_ if l_ > 0 else np.inf, "win_%": (n > 0).mean() * 100,
                    "brut_moy_%": trades["gross"].mean() * 100, "net_moy_%": n.mean() * 100})
    else:
        out.update({"pf": np.nan, "win_%": np.nan, "brut_moy_%": np.nan, "net_moy_%": np.nan})
    return out


def random_benchmark(df, trades, mode, cost, n_sim=1000):
    """Moyenne nette par trade de 1 000 stratégies au hasard (même nombre de trades, mêmes durées)."""
    r = (df.open.shift(-1) / df.open - 1).fillna(0.0).to_numpy()
    cum = np.concatenate([[0.0], np.cumsum(r)])
    durs = trades["bars"].to_numpy(); n = len(durs); N = len(r)
    means = []
    batch = max(1, 2_000_000 // max(n, 1))
    for b in range(0, n_sim, batch):
        k = min(batch, n_sim - b)
        starts = RNG.integers(0, N - durs.max() - 1, size=(k, n))
        g = cum[starts + durs[None, :]] - cum[starts]
        if mode == "longshort":
            g = g * RNG.choice([-1.0, 1.0], size=g.shape)
        means.append(g.mean(axis=1))
    return (np.concatenate(means) - 2 * cost) * 100


def load_asset(sym, tf):
    base = data.load("5m", start=(2020, 1), end=(2026, 11), sym=sym)
    df = base if tf == "5m" else data.resample(base, {"15m": "15min", "1h": "1h"}[tf])
    df = df.dropna()
    fd = data_funding.load(sym, start=(2020, 1), end=(2026, 11))           # somme journalière
    bars_per_day = 1440 / TFS[tf]
    fb = (fd / bars_per_day).reindex(df.index.floor("1D")).fillna(0.0)
    fb.index = df.index
    return df, fb


def main():
    rows, plateau_rows, finals = [], [], []
    cache_dir = os.path.join(HERE, "data", "exp14_cache"); os.makedirs(cache_dir, exist_ok=True)
    for sym, tf in itertools.product(ASSETS, TFS):
        ck = os.path.join(cache_dir, f"{sym}_{tf}.pkl")
        if os.path.exists(ck):                       # reprise : combinaison déjà calculée
            r_, f_ = pd.read_pickle(ck); rows += r_; finals += f_
            print(f"{sym} {tf}: repris du cache", flush=True); continue
        n_rows, n_fin = len(rows), len(finals)
        df, fb = load_asset(sym, tf)
        print(f"{sym} {tf}: {len(df)} bougies", flush=True)
        ctx: dict = {}
        sl, cl = slice(*STUDY), slice(*CONTROL)
        for fam, (fn, grid) in GRIDS.items():
            for mode in ("long", "longshort"):
                res = []
                for vals in itertools.product(*grid.values()):
                    params = dict(zip(grid.keys(), vals))
                    sig = fn(df, ctx, mode, **params)
                    net, tr = simulate(df, sig, fb, COST_BASE)
                    trs, trc = tr[tr.time <= STUDY[1]], tr[tr.time >= CONTROL[0]]
                    s_st = stats(net[sl], trs); s_ct = stats(net[cl], trc)
                    res.append((params, sig, s_st, s_ct, trc))
                    rows.append({"actif": sym, "tf": tf, "famille": fam, "mode": mode, "params": params,
                                 **{f"etude_{k}": v for k, v in s_st.items()},
                                 **{f"controle_{k}": v for k, v in s_ct.items()}})
                plateau = np.mean([(r[2]["total_%"] > 0) and (r[3]["total_%"] > 0) for r in res]) * 100
                best = max(res, key=lambda r: r[2]["total_%"])        # choisi sur l'ÉTUDE uniquement
                params, sig, s_st, s_ct, trc = best
                net_p, tr_p = simulate(df, sig, fb, COST_PRUDENT)
                s_pr = stats(net_p[cl], tr_p[tr_p.time >= CONTROL[0]])
                net_b, _ = simulate(df, sig, fb, COST_BASE)
                years = {y: (1 + net_b[f"{y}-01-01":f"{y}-12-31"]).prod() - 1 for y in (2024, 2025, 2026)}
                rand95 = np.nan
                if len(trc) >= 30:
                    rnd = random_benchmark(df.loc[cl], trc, mode, COST_BASE)
                    rand95 = float(np.percentile(rnd, 95))
                crit = {
                    "C1_rentable": s_ct["total_%"] > 0 and s_ct["pf"] >= 1.2,
                    "C2_prudent": s_pr["total_%"] > 0,
                    "C3_200trades": s_ct["trades"] >= 200,
                    "C4_brut2x": (s_ct["brut_moy_%"] or 0) >= 0.28,
                    "C5_plateau60": plateau >= 60,
                    "C6_2ans_sur3": sum(v > 0 for v in years.values()) >= 2,
                    "C7_dd20": s_ct["max_dd_%"] >= -20,
                    "C8_hasard95": bool(np.isfinite(rand95) and s_ct["net_moy_%"] > rand95),
                }
                finals.append({"actif": sym, "tf": tf, "famille": fam, "mode": mode, "params": params,
                               "plateau_%": plateau, "etude_total_%": s_st["total_%"],
                               "ctrl_total_%": s_ct["total_%"], "ctrl_pf": s_ct["pf"], "ctrl_trades": s_ct["trades"],
                               "ctrl_brut_moy_%": s_ct["brut_moy_%"], "ctrl_net_moy_%": s_ct["net_moy_%"],
                               "ctrl_dd_%": s_ct["max_dd_%"], "prudent_total_%": s_pr["total_%"],
                               "ans_positifs": sum(v > 0 for v in years.values()), "hasard_p95_%": rand95,
                               **crit, "TOUS": all(crit.values())})
                print(f"  {fam:18s} {mode:9s} best={params} ctrl={s_ct['total_%']:8.1f}% pf={s_ct['pf']:.2f} "
                      f"plateau={plateau:5.1f}% critères={sum(crit.values())}/8", flush=True)
        pd.to_pickle((rows[n_rows:], finals[n_fin:]), ck)
    out = os.path.join(HERE, "results")
    os.makedirs(out, exist_ok=True)
    pd.DataFrame(rows).to_csv(os.path.join(out, "EXP14_toutes_variantes.csv"), index=False)
    fin = pd.DataFrame(finals)
    fin.to_csv(os.path.join(out, "EXP14_selection.csv"), index=False)
    print("\nCandidats remplissant TOUS les critères 1-8 :")
    print(fin[fin.TOUS] if fin.TOUS.any() else "AUCUN")
    return fin


if __name__ == "__main__":
    main()
