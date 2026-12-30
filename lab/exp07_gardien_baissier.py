"""
EXPÉRIENCE 07 — « Gardien baissier » : gagner aussi pendant les baisses ?

Idée : le gardien actuel est en euros pendant les tendances baissières. On teste une règle MIROIR qui vend
à découvert (marge Kraken Pro, levier 1) pendant ces périodes.

Règles (miroir exact du gardien, entrée « état ») :
  - ACHAT (long)     : EMA rapide > EMA lente ET clôture > EMA200 ; sortie quand rapide < lente.
  - VENTE À DÉCOUVERT : EMA rapide < EMA lente ET clôture < EMA200 ; rachat quand rapide > lente.
  Les deux ne peuvent jamais être actives en même temps (rapide > lente OU < lente).
  Stop de protection 12 ATR suiveur des deux côtés (décision du 22/11, EXP06) :
  long = plus haut depuis l'entrée − 12 ATR ; court = plus bas depuis l'entrée + 12 ATR.

Coûts (page officielle Kraken « margin fees », mise à jour du 28/07/2026) :
  - frais de transaction : limit 0,40 % (sorties sur signal) ; stop = immédiat 0,80 % + 0,5 % de glissement ;
  - marge BTC : 0,01 % à l'ouverture + 0,01 % toutes les 4 h (= 0,06 %/jour) ; ETH : 0,02 % + 0,02 %/4 h (hypothèse prudente).
  Scénario pessimiste : ordres immédiats 0,80 % partout.

Hypothèse fixée AVANT : ajouter le côté baissier améliore le rapport rendement ÷ |perte max| du gardien seul,
sur l'étude (2020-2023) ET le contrôle (2024-2026), pour la majorité des 16 réglages, sur BTC ET ETH.
Sinon : rejeté.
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

IS, OOS = ("2020-01-01", "2023-12-31"), ("2024-01-01", "2100-01-01")
GRID = list(itertools.product((10, 15, 20, 30), (40, 50, 75, 100)))
MARGIN = {"BTC": (0.0001, 0.0006), "ETH": (0.0002, 0.0012)}  # (ouverture, rollover par jour)
SCENARIOS = {
    "limit 0,40 %": dict(fee=0.004, slip=0.0),
    "immédiat 0,80 %": dict(fee=0.008, slip=0.0005),
}
STOP_FEE, STOP_SLIP, STOP_K = 0.008, 0.005, 12.0


def atr(d, n=14):
    pc = d.close.shift(1)
    tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def simulate(d, fast, slow, allow_short, fee, slip, m_open, m_day):
    """Un compte, levier 1 : long, euros ou court. Signaux à la clôture, exécution à l'ouverture suivante."""
    f, s, t = S.ema(d.close, fast), S.ema(d.close, slow), S.ema(d.close, 200)
    long_ok = ((f > s) & (d.close > t)).to_numpy()
    long_exit = (f < s).to_numpy()
    short_ok = ((f < s) & (d.close < t)).to_numpy() if allow_short else np.zeros(len(d), bool)
    short_exit = (f > s).to_numpy()
    o, h, l, c = (d[k].to_numpy() for k in ("open", "high", "low", "close"))
    a = atr(d).to_numpy()
    eq = np.empty(len(d))
    cash, side, qty, px_in, ext, stop, roll = 1.0, 0, 0.0, 0.0, 0.0, 0.0, 0.0
    pending = 0  # +1 entrer long, -1 entrer court, 2 sortir
    trades = []

    def close_pos(i, price, f_, sl_):
        nonlocal cash, side, qty, roll
        if side == 1:
            got = qty * price * (1 - sl_) * (1 - f_)
            trades.append(got / cash_in - 1)
            cash = got
        elif side == -1:
            pb = price * (1 + sl_)
            cash = cash + qty * (px_in - pb) - qty * pb * f_ - roll
            trades.append(cash / cash_in - 1)
        side, qty, roll = 0, 0.0, 0.0

    cash_in = 1.0
    for i in range(len(d)):
        if i > 0 and pending:
            if pending == 2 and side != 0:
                close_pos(i, o[i], fee, slip)
            elif pending in (1, -1) and side == 0:
                cash_in = cash
                if pending == 1:
                    p = o[i] * (1 + slip)
                    qty = cash * (1 - fee) / p
                    side, px_in, ext = 1, p, h[i]
                    stop = o[i] - STOP_K * a[i - 1]
                else:
                    p = o[i] * (1 - slip)
                    qty = cash / p
                    cash -= cash * (fee + m_open)
                    side, px_in, ext = -1, p, l[i]
                    stop = o[i] + STOP_K * a[i - 1]
            pending = 0
        # stop chez Kraken (niveau connu avant la bougie)
        if side == 1 and l[i] <= stop:
            close_pos(i, min(o[i], stop), STOP_FEE, STOP_SLIP)
        elif side == -1 and h[i] >= stop:
            close_pos(i, max(o[i], stop), STOP_FEE, STOP_SLIP)
        if side == -1:
            roll += m_day * qty * c[i]
        # mise à jour du stop suiveur et signaux (clôture)
        if side == 1:
            ext = max(ext, h[i]); stop = max(stop, ext - STOP_K * a[i])
            if long_exit[i]:
                pending = 2
        elif side == -1:
            ext = min(ext, l[i]); stop = min(stop, ext + STOP_K * a[i])
            if short_exit[i]:
                pending = 2
        elif i >= 200:
            if long_ok[i]:
                pending = 1
            elif short_ok[i]:
                pending = -1
        eq[i] = (qty * c[i] * (1 - fee) if side == 1 else
                 cash + qty * (px_in - c[i]) - roll if side == -1 else cash)
        if eq[i] <= 0:  # liquidation totale (ne devrait pas arriver avec le stop)
            eq[i:] = 0.0
            break
    if side != 0:
        close_pos(len(d) - 1, c[-1], fee, slip)
        eq[-1] = cash
    return pd.Series(eq, index=d.index), trades


def stats(eq):
    if eq.iloc[0] <= 0:
        return np.nan, np.nan, np.nan
    e = eq / eq.iloc[0]
    tot = (e.iloc[-1] - 1) * 100
    dd = (e / e.cummax() - 1).min() * 100
    return tot, dd, tot / abs(dd) if dd < 0 else np.inf


def md(df):
    cols = list(df.columns)
    return ("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n"
            + "\n".join("| " + " | ".join(str(v) for v in r) + " |" for r in df.values))


def main():
    rows, yearly_rows = [], []
    for asset, sym in (("BTC", "BTCEUR"), ("ETH", "ETHEUR")):
        d = data.load("1d", start=(2020, 1), sym=sym)
        m_open, m_day = MARGIN[asset]
        for sc, kw in SCENARIOS.items():
            for pname, (a, b) in (("étude 2020-2023", IS), ("contrôle 2024-2026", OOS)):
                res = {"gardien seul (long)": [], "gardien + baissier": []}
                ntr = {"gardien seul (long)": [], "gardien + baissier": []}
                for fast, slow in GRID:
                    for label, allow in (("gardien seul (long)", False), ("gardien + baissier", True)):
                        eq, tr = simulate(d, fast, slow, allow, kw["fee"], kw["slip"], m_open, m_day)
                        res[label].append(stats(eq.loc[a:b]))
                        ntr[label].append(len(tr))
                base = np.array(res["gardien seul (long)"])
                for label, vals in res.items():
                    v = np.array(vals)
                    first = label.startswith("gardien seul")
                    rows.append({
                        "marché": asset, "frais": sc, "période": pname, "version": label,
                        "rendement médian %": round(float(np.nanmedian(v[:, 0])), 1),
                        "perte max médiane %": round(float(np.nanmedian(v[:, 1])), 1),
                        "rendement ÷ perte max": round(float(np.nanmedian(v[:, 2])), 2),
                        "% réglages : meilleur ratio": "—" if first else int(round(100 * np.mean(v[:, 2] > base[:, 2]))),
                    })
            if sc == "limit 0,40 %":
                for label, allow in (("gardien seul", False), ("gardien + baissier", True)):
                    eq, _ = simulate(d, 20, 50, allow, kw["fee"], kw["slip"], m_open, m_day)
                    y = eq.resample("YE").last()
                    y0 = pd.concat([pd.Series([1.0], index=[y.index[0]]), y.iloc[:-1]]).values
                    row = {"marché": asset, "version": label}
                    row.update({str(ix.year): round((v / p - 1) * 100) for ix, v, p in zip(y.index, y.values, y0)})
                    yearly_rows.append(row)
                bh = d.close.resample("YE").last() / d.close.resample("YE").first() - 1
                row = {"marché": asset, "version": "acheter et garder"}
                row.update({str(ix.year): round(v * 100) for ix, v in bh.items()})
                yearly_rows.append(row)
    res_dir = os.path.join(HERE, "results"); os.makedirs(res_dir, exist_ok=True)
    out = [f"# EXPÉRIENCE 07 — Gardien baissier (vente à découvert) ({date.today().isoformat()})", "",
           "16 réglages EMA voisins + filtre EMA200, journalier, stop suiveur 12 ATR des deux côtés, levier 1.",
           "Coûts de marge Kraken : BTC 0,01 % + 0,01 %/4 h ; ETH 0,02 % + 0,02 %/4 h (hypothèse prudente).", "",
           "## Comparaison (médiane des 16 réglages)", "", md(pd.DataFrame(rows)), "",
           "## Année par année (réglage 20/50, ordres limit, rendement %)", "",
           "Note : 2020 commence en juillet pour les stratégies (chauffe de l'EMA200).", "",
           md(pd.DataFrame(yearly_rows).fillna("")), ""]
    path = os.path.join(res_dir, "EXP07_gardien_baissier.md")
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path)


if __name__ == "__main__":
    main()
