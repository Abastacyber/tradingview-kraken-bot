"""
ORION THUNDER — EXP15 : méthode du propriétaire (Heikin Ashi + moyenne mobile + MACD + Bollinger) et levier.

Critères fixés AVANT les tests : docs/thunder/EXP15_CRITERES_LEVIER.md (13/12/2026).

Simulation (mêmes règles qu'EXP14) : signal à la clôture, exécution à l'ouverture suivante, rendements open-to-open,
coûts à chaque changement de position, coût de détention (funding / frais de nuit), étude 2020-2023 / contrôle 2024-11/2026.
Deux durées : « soir » (fermeture forcée chaque soir) et « signal » (position gardée jusqu'au signal de sortie).
Cryptos : jugées en PORTEFEUILLE (moyenne à poids égaux des 10 cryptos, même règle et même réglage partout).
Levier : simulé à part (1, 2, 5, 10) avec fermeture automatique si la perte d'un trade atteint 50 % du capital.

Lancer : python lab/exp15_levier_proprio.py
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
from exp14_thunder_intraday import (combine, ema, heikin_ashi, state, stats,  # noqa: E402
                                    strat_bb_break, strat_bb_revert, strat_heikin, strat_macd)

STUDY = ("2020-01-01", "2023-12-31")
CONTROL = ("2024-01-01", "2026-11-30")
TFS = {"1h": 60, "2h": 120}
LEVERS = [1, 2, 5, 10]
RNG = np.random.default_rng(15)

# coût par ordre = frais taker Kraken 0,05 % + glissement 0,02 % + demi-écart Kraken mesuré le 12/12 (EXP14a)
SPREAD = {"BTC": .0021, "ETH": .0068, "SOL": .0174, "XRP": .0128, "DOGE": .042, "ADA": .0484,
          "LTC": .0504, "LINK": .056, "AVAX": .0524, "BNB": .0489}   # en %
CRYPTOS = {k: 0.0007 + v / 100 / 2 for k, v in SPREAD.items()}
GOLD_SIDE = 0.00015          # eToro or : demi-écart ≈ 0,006 % + glissement 0,01 % → ≈ 0,03 % l'aller-retour
GOLD_NIGHT = 0.0002          # frais de nuit estimés, payés à l'achat comme à la vente
ALT_FUNDING_DAY = 0.0002     # funding par jour pour les cryptos sans historique (≈ moyenne BTC/ETH mesurée)


# ---------------------------------------------------------------- stratégies
def strat_proprio(df, ctx, mode, ema_n, k, bb_n):
    """Les 4 indicateurs du propriétaire d'accord pour entrer ; sortie si Heikin Ashi change de couleur ou MACD se retourne."""
    if "ha" not in ctx:
        ctx["ha"] = heikin_ashi(df)
    ho, hc = ctx["ha"]
    green, red = hc > ho, hc < ho
    g = green.astype(int).rolling(k).sum() == k
    r = red.astype(int).rolling(k).sum() == k
    m = ema(df.close, 12) - ema(df.close, 26); sg = ema(m, 9)
    mid = df.close.rolling(bb_n).mean()
    e = ema(df.close, ema_n)
    long_in = g & (df.close > e) & (m > sg) & (df.close > mid)
    short_in = r & (df.close < e) & (m < sg) & (df.close < mid)
    return combine(state(long_in, red | (m < sg)), state(short_in, green | (m > sg)), mode)


def strat_ema_cross(df, ctx, mode, fast, slow):
    f, s = ema(df.close, fast), ema(df.close, slow)
    return combine((f > s).astype(float), (f < s).astype(float), mode)


def strat_donchian(df, ctx, mode, n):
    hi = df.high.rolling(n).max().shift(1); lo = df.low.rolling(n).min().shift(1)
    hi2 = df.high.rolling(n // 2).max().shift(1); lo2 = df.low.rolling(n // 2).min().shift(1)
    return combine(state(df.close > hi, df.close < lo2), state(df.close < lo, df.close > hi2), mode)


GRIDS = {
    "PROPRIO_4_indicateurs": (strat_proprio, {"ema_n": [50, 100, 200], "k": [1, 2], "bb_n": [20, 30]}),
    "heikin_ashi": (strat_heikin, {"ema_n": [50, 100, 200], "k": [1, 2, 3]}),
    "macd": (strat_macd, {"fast": [8, 12, 16], "slow": [21, 26, 34], "sig": [7, 9, 12]}),
    "bollinger_retour": (strat_bb_revert, {"n": [15, 20, 30], "k": [1.5, 2.0, 2.5]}),
    "bollinger_cassure": (strat_bb_break, {"n": [15, 20, 30], "k": [1.5, 2.0, 2.5]}),
    "ema_croisement": (strat_ema_cross, {"fast": [10, 20, 30], "slow": [50, 100, 200]}),
    "donchian": (strat_donchian, {"n": [10, 20, 50, 100]}),
}


# ---------------------------------------------------------------- données
def load_market(name, tf):
    sym = "PAXGUSDT" if name == "OR" else f"{name}USDT"
    base = data.load("1h", start=(2020, 1), end=(2026, 11), sym=sym)
    df = base if tf == "1h" else data.resample(base, "2h")
    df = df.dropna()
    if name == "OR":
        # l'or réel ne cote pas le week-end : on retire ces heures (le jeton PAXG, lui, cote 24 h/24)
        wd, hr = df.index.dayofweek, df.index.hour
        df = df[~((wd == 5) | ((wd == 4) & (hr >= 21)) | ((wd == 6) & (hr < 22)))]
    return df


def holding_cost(name, df, tf):
    """Coût de détention par bougie, pour une position acheteuse (+) ; la vente reçoit (cryptos) ou paie aussi (or)."""
    if name == "OR":
        start = df.index; end = start + pd.Timedelta(minutes=TFS[tf])
        t21 = start.normalize() + pd.Timedelta(hours=21)
        night = ((start <= t21) & (end > t21)).astype(float)
        return pd.Series(night * GOLD_NIGHT, index=df.index), True
    per_bar = TFS[tf] / 1440
    if name in ("BTC", "ETH"):
        fd = data_funding.load(f"{name}USDT", start=(2020, 1), end=(2026, 11))
        fb = fd.reindex(df.index.floor("1D")).fillna(ALT_FUNDING_DAY).to_numpy() * per_bar
        return pd.Series(fb, index=df.index), False
    return pd.Series(ALT_FUNDING_DAY * per_bar, index=df.index), False


def day_close_mask(name, df):
    """Dernière bougie avant la fermeture du soir : 20 h UTC pour l'or (avant les frais de nuit), minuit UTC pour les cryptos."""
    if name == "OR":
        key = (df.index - pd.Timedelta(hours=21)).floor("1D")
    else:
        key = df.index.floor("1D")
    k = pd.Series(key, index=df.index)
    return (k.shift(-1) != k).to_numpy()


# ---------------------------------------------------------------- simulation (levier 1)
def simulate(df, sig, hold, side_cost, both_pay, close_mask):
    sig = sig.to_numpy(dtype=float).copy()
    if close_mask is not None:
        sig[close_mask] = 0.0
    p = np.concatenate([[0.0], sig[:-1]])
    r = (df.open.shift(-1) / df.open - 1).fillna(0.0).to_numpy()
    h = hold.to_numpy()
    carry = np.abs(p) * h if both_pay else p * h
    dp = np.abs(np.diff(np.concatenate([[0.0], p])))
    gross_bar = p * r - carry
    net = gross_bar - side_cost * dp
    change = np.concatenate([[True], p[1:] != p[:-1]])
    tid = np.cumsum(change); mask = p != 0
    if not mask.any():
        t = pd.DataFrame({"start": pd.Series(dtype=int), "bars": pd.Series(dtype=int), "side": pd.Series(dtype=float),
                          "gross": pd.Series(dtype=float), "net": pd.Series(dtype=float),
                          "time": pd.Series(dtype="datetime64[ns, UTC]")})
        return pd.Series(net, index=df.index), t, p
    g = pd.DataFrame({"tid": tid[mask], "gross": gross_bar[mask], "i": np.arange(len(p))[mask], "side": p[mask]})
    t = g.groupby("tid").agg(start=("i", "first"), bars=("i", "size"), side=("side", "first"), gross=("gross", "sum"))
    t["net"] = t["gross"] - 2 * side_cost
    t["time"] = df.index[t["start"].to_numpy()]
    return pd.Series(net, index=df.index), t.reset_index(drop=True), p


def rand_means(df_ctrl, trades, mode, side_cost, n_sim=1000):
    r = (df_ctrl.open.shift(-1) / df_ctrl.open - 1).fillna(0.0).to_numpy()
    cum = np.concatenate([[0.0], np.cumsum(r)])
    d = trades["bars"].to_numpy(); n = len(d); N = len(r)
    out = []
    batch = max(1, 2_000_000 // max(n, 1))
    for b in range(0, n_sim, batch):
        k = min(batch, n_sim - b)
        s = RNG.integers(0, N - d.max() - 1, size=(k, n))
        g = cum[s + d[None, :]] - cum[s]
        if mode == "longshort":
            g = g * RNG.choice([-1.0, 1.0], size=g.shape)
        out.append(g.sum(axis=1) - 2 * side_cost * n)
    return np.concatenate(out), n     # sommes (pour pouvoir regrouper plusieurs marchés)


# ---------------------------------------------------------------- simulation avec levier
def leverage_run(df, p, net1, L):
    """Capital qui part de 100 € ; position = capital × L ; coupure à -50 % du capital sur un trade."""
    o = df.open.to_numpy(); lo = df.low.to_numpy(); hi = df.high.to_numpy()
    E = 100.0; E_in = E; cum = 0.0; cut = False; n_cut = 0
    eq = np.empty(len(p)); prev = 0.0
    for i in range(len(p)):
        pi = p[i]
        if pi != prev:
            cut = False; cum = 0.0; E_in = E
        if pi != 0 and not cut:
            adverse = (lo[i] / o[i] - 1) if pi > 0 else -(hi[i] / o[i] - 1)
            if L * (cum + adverse) <= -0.5:
                E = E_in * 0.5; cut = True; n_cut += 1
            else:
                cum += net1[i] if True else 0.0
                E = E * (1 + L * net1[i]) if E > 0 else 0.0
        elif pi == 0:
            E = E * (1 + L * net1[i])       # coût de sortie éventuel (net1 négatif au changement)
        E = max(E, 0.0)
        eq[i] = E; prev = pi
    s = pd.Series(eq, index=df.index)
    return s, n_cut


def ctrl_stats_from_equity(eq):
    e = eq[CONTROL[0]:CONTROL[1]]
    if not len(e):
        return np.nan, np.nan
    e = e / e.iloc[0] * 100
    return e.iloc[-1] - 100, (e / e.cummax() - 1).min() * 100


# ---------------------------------------------------------------- programme principal
def main():
    markets = list(CRYPTOS) + ["OR"]
    rows = []
    cache = {}
    for tf in TFS:
        loaded = {}
        for m in markets:
            df = load_market(m, tf)
            hold, both = holding_cost(m, df, tf)
            loaded[m] = (df, hold, both, day_close_mask(m, df))
        print(f"données {tf} chargées", flush=True)
        for fam, (fn, grid) in GRIDS.items():
            for mode, horizon in itertools.product(("long", "longshort"), ("soir", "signal")):
                for vals in itertools.product(*grid.values()):
                    params = dict(zip(grid.keys(), vals))
                    for m in markets:
                        df, hold, both, cm = loaded[m]
                        ctx = cache.setdefault((tf, m), {})
                        sig = fn(df, ctx, mode, **params)
                        side = GOLD_SIDE if m == "OR" else CRYPTOS[m]
                        out = {}
                        for lab, mult in (("base", 1), ("prudent", 2)):
                            net, tr, p = simulate(df, sig, hold * mult, side * mult, both,
                                                  cm if horizon == "soir" else None)
                            out[lab] = (net, tr, p)
                        net, tr, p = out["base"]
                        sl, cl = slice(*STUDY), slice(*CONTROL)
                        trs, trc = tr[tr.time <= STUDY[1]], tr[tr.time >= CONTROL[0]]
                        rows.append({
                            "tf": tf, "famille": fam, "mode": mode, "duree": horizon, "params": str(params), "marche": m,
                            "etude_total": (1 + net[sl]).prod() - 1, "ctrl_total": (1 + net[cl]).prod() - 1,
                            "prudent_ctrl_total": (1 + out["prudent"][0][cl]).prod() - 1,
                            "ctrl_trades": len(trc), "ctrl_gross_sum": trc.gross.sum(), "ctrl_net_sum": trc.net.sum(),
                            "ctrl_win_sum": trc.net[trc.net > 0].sum(), "ctrl_loss_sum": -trc.net[trc.net <= 0].sum(),
                            "side_cost": side,
                            **{f"y{y}": (1 + net[f"{y}-01-01":f"{y}-12-31"]).prod() - 1 for y in (2024, 2025, 2026)},
                        })
            print(f"  {tf} {fam} fini", flush=True)
    res = pd.DataFrame(rows)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    res.to_csv(os.path.join(HERE, "results", "EXP15_toutes_variantes.csv"), index=False)
    judge(res, loaded_by_tf={tf: None for tf in TFS})
    return res


def judge(res, loaded_by_tf=None):
    """Applique les critères. Cryptos en portefeuille (moyenne des rendements des 10 marchés), or seul."""
    out = []
    keys = ["tf", "famille", "mode", "duree"]
    for grp_name, mk in (("CRYPTOS", res.marche != "OR"), ("OR", res.marche == "OR")):
        sub = res[mk]
        for key, g in sub.groupby(keys):
            per_param = g.groupby("params").agg(
                etude=("etude_total", "mean"), ctrl=("ctrl_total", "mean"), prudent=("prudent_ctrl_total", "mean"),
                trades=("ctrl_trades", "sum"), gross=("ctrl_gross_sum", "sum"), win=("ctrl_win_sum", "sum"),
                loss=("ctrl_loss_sum", "sum"), cost=("side_cost", "mean"),
                part_pos=("ctrl_total", lambda x: (x > 0).mean()),
                y2024=("y2024", "mean"), y2025=("y2025", "mean"), y2026=("y2026", "mean"))
            plateau = ((per_param.etude > 0) & (per_param.ctrl > 0)).mean()
            best_p = per_param.etude.idxmax()          # réglage choisi sur l'ÉTUDE seulement
            b = per_param.loc[best_p]
            gross_mean = b.gross / b.trades if b.trades else np.nan
            crit = {
                "C1_rentable": b.ctrl > 0 and (b.win / b.loss if b.loss > 0 else np.inf) >= 1.2,
                "C2_prudent": b.prudent > 0,
                "C3_200trades": b.trades >= 200,
                "C4_brut2x": bool(gross_mean >= 2 * 2 * b.cost) if np.isfinite(gross_mean) else False,
                "C5_plateau60": plateau >= 0.6,
                "C6_2ans_sur3": sum(v > 0 for v in (b.y2024, b.y2025, b.y2026)) >= 2,
                "C10_60pct_marches": (b.part_pos >= 0.6) if grp_name == "CRYPTOS" else True,
            }
            out.append({"groupe": grp_name, **dict(zip(keys, key)), "params": best_p,
                        "etude_moy_%": b.etude * 100, "ctrl_moy_%": b.ctrl * 100, "prudent_ctrl_%": b.prudent * 100,
                        "pf": b.win / b.loss if b.loss > 0 else np.inf, "trades_ctrl": int(b.trades),
                        "brut_moy_%": gross_mean * 100, "cout_AR_%": 2 * b.cost * 100,
                        "part_marches_pos_%": b.part_pos * 100, "plateau_%": plateau * 100, **crit,
                        "PASSE_C1_C6_C10": all(crit.values())})
    sel = pd.DataFrame(out)
    sel.to_csv(os.path.join(HERE, "results", "EXP15_selection.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(sel.sort_values("ctrl_moy_%", ascending=False).head(25).round(3).to_string(index=False))
    print("\nPassent C1-C6 + C10 :", int(sel.PASSE_C1_C6_C10.sum()))
    return sel


def leverage_report(res, sel):
    """Levier 1-2-5-10 pour la méthode du propriétaire (et pour toute stratégie qui passe l'étape 1)."""
    pick = sel[(sel.famille == "PROPRIO_4_indicateurs") | sel.PASSE_C1_C6_C10]
    rows = []
    for _, s in pick.iterrows():
        mk = [m for m in (list(CRYPTOS) + ["OR"]) if (m == "OR") == (s.groupe == "OR")]
        fn, _ = GRIDS[s.famille]; params = eval(s.params)  # noqa: S307 (texte écrit par ce script)
        for L in LEVERS:
            ctrl, dds, cuts, ruin = [], [], 0, 0
            for m in mk:
                df = load_market(m, s.tf); hold, both = holding_cost(m, df, s.tf)
                sig = fn(df, {}, s["mode"], **params)
                side = GOLD_SIDE if m == "OR" else CRYPTOS[m]
                net, _, p = simulate(df, sig, hold, side, both, day_close_mask(m, df) if s.duree == "soir" else None)
                ctrl_df = df[CONTROL[0]:CONTROL[1]]
                i0 = df.index.get_indexer([ctrl_df.index[0]])[0]
                eq, nc = leverage_run(ctrl_df, p[i0:], net.to_numpy()[i0:], L)
                tot, dd = ctrl_stats_from_equity(eq)
                ctrl.append(tot); dds.append(dd); cuts += nc; ruin += int(eq.min() < 10)
            rows.append({"groupe": s.groupe, "tf": s.tf, "famille": s.famille, "mode": s["mode"], "duree": s.duree,
                         "params": s.params, "levier": L, "ctrl_moy_100€_fin": 100 + np.mean(ctrl),
                         "pire_marche_100€_fin": 100 + np.min(ctrl), "perte_max_moy_%": np.mean(dds),
                         "coupures_auto": cuts, "marches_ruines(<10€)": ruin, "nb_marches": len(mk)})
    lev = pd.DataFrame(rows)
    lev.to_csv(os.path.join(HERE, "results", "EXP15_levier.csv"), index=False)
    print(lev.round(1).to_string(index=False))
    return lev


def finalists(sel):
    """C7 (perte max ≤ 20 % du portefeuille en contrôle) et C8 (hasard : 95 % ; 99 % pour l'or seul) pour ceux qui passent."""
    rows = []
    for _, s in sel[sel.PASSE_C1_C6_C10].iterrows():
        mk = [m for m in (list(CRYPTOS) + ["OR"]) if (m == "OR") == (s.groupe == "OR")]
        fn, _ = GRIDS[s.famille]; params = eval(s.params)  # noqa: S307
        nets, rsum, n_tot, real_sum = [], 0, 0, 0.0
        for m in mk:
            df = load_market(m, s.tf); hold, both = holding_cost(m, df, s.tf)
            sig = fn(df, {}, s["mode"], **params)
            side = GOLD_SIDE if m == "OR" else CRYPTOS[m]
            net, tr, _ = simulate(df, sig, hold, side, both, day_close_mask(m, df) if s.duree == "soir" else None)
            nets.append(net[CONTROL[0]:CONTROL[1]])
            trc = tr[tr.time >= CONTROL[0]]
            if len(trc) >= 30:
                sums, n = rand_means(df[CONTROL[0]:CONTROL[1]], trc, s["mode"], side)
                rsum = rsum + sums; n_tot += n; real_sum += trc.net.sum()
        port = pd.concat(nets, axis=1).fillna(0.0).mean(axis=1)
        eq = (1 + port).cumprod(); dd = (eq / eq.cummax() - 1).min() * 100
        q = 99 if s.groupe == "OR" else 95
        thr = np.percentile(rsum / n_tot, q) * 100 if n_tot else np.nan
        real = real_sum / n_tot * 100 if n_tot else np.nan
        rows.append({**s.to_dict(), "C7_dd_%": dd, "C7_ok": dd >= -20, f"C8_hasard_seuil_%": thr, "C8_reel_%": real,
                     "C8_ok": bool(real > thr), "TOUS_C1_C8_C10": bool(dd >= -20 and real > thr)})
    f = pd.DataFrame(rows)
    f.to_csv(os.path.join(HERE, "results", "EXP15_finalistes.csv"), index=False)
    print("\nFinalistes :"); print(f.round(3).to_string(index=False) if len(f) else "AUCUN")
    return f


if __name__ == "__main__":
    r = main()
    s = pd.read_csv(os.path.join(HERE, "results", "EXP15_selection.csv"))
    finalists(s)
    leverage_report(r, s)
