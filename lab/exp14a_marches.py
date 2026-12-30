"""
ORION THUNDER — EXP14a : quel marché pour du day trading chez Kraken Derivatives EU ?

Question simple : sur quel marché le MOUVEMENT intraday est-il le plus grand par rapport au COÛT d'un aller-retour ?
Ce n'est pas un test de stratégie : c'est la « place disponible » pour gagner une fois les frais payés.

Mesures (bougies 1 h) :
- amplitude moyenne d'une journée ((plus haut - plus bas) / ouverture) ;
- mouvement moyen d'une heure (|rendement 1 h|) ;
- coût aller-retour = 2 x (0,05 % taker + demi-écart achat/vente actuel Kraken + 0,02 % glissement) ;
- ratio = amplitude journalière / coût (plus c'est grand, mieux c'est) ;
- autocorrélation des rendements 1 h (> 0 : les mouvements ont tendance à continuer ; < 0 : à revenir).

Données : (1) bougies Kraken Futures PF_* (API publique, ≈ 12 derniers mois) ;
(2) archives Binance spot 2024 → 11/2026 pour un historique plus long (PAXG = jeton adossé à l'or).
Lancer : python lab/exp14a_marches.py
"""
from __future__ import annotations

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

KRAKEN = {"BTC": "PF_XBTUSD", "ETH": "PF_ETHUSD", "SOL": "PF_SOLUSD", "XRP": "PF_XRPUSD",
          "OR (XAU)": "PF_XAUUSD", "OR (PAXG)": "PF_PAXGUSD"}
BINANCE = {"BTC": "BTCUSDT", "ETH": "ETHUSDT", "SOL": "SOLUSDT", "XRP": "XRPUSDT", "OR (PAXG)": "PAXGUSDT"}
FEE, SLIP = 0.0005, 0.0002
API = "https://futures.kraken.com"


def _get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read())


def kraken_candles(sym, days=365):
    cache = os.path.join(HERE, "data", "kraken_futures", f"{sym}_1h.csv")
    if os.path.exists(cache) and time.time() - os.path.getmtime(cache) < 86400:
        return pd.read_csv(cache, index_col=0, parse_dates=True)
    end = int(time.time()); start = end - days * 86400
    out = []; t = start
    while t < end:
        d = _get(f"{API}/api/charts/v1/trade/{sym}/1h?from={t}&to={min(end, t + 2000 * 3600)}")
        c = d.get("candles", [])
        if c:
            out += c
        t += 2000 * 3600
        time.sleep(1)
    df = pd.DataFrame(out).drop_duplicates("time")
    df.index = pd.to_datetime(df.pop("time"), unit="ms", utc=True)
    df = df.astype(float).sort_index()
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    df.to_csv(cache)
    return df


def spreads():
    t = _get(f"{API}/derivatives/api/v3/tickers")["tickers"]
    out = {}
    for x in t:
        if x.get("bid") and x.get("ask"):
            out[x["symbol"]] = (x["ask"] - x["bid"]) / ((x["ask"] + x["bid"]) / 2)
            out[x["symbol"] + "_vol"] = x.get("volumeQuote", 0)
    return out


def measure(df, cost):
    df = df[(df.volume > 0)] if "volume" in df else df
    day = df.resample("1D").agg({"open": "first", "high": "max", "low": "min"}).dropna()
    rng = ((day.high - day.low) / day.open).mean()
    r = df.close.pct_change().dropna()
    return {"amplitude_jour_%": rng * 100, "mouv_1h_%": r.abs().mean() * 100,
            "cout_AR_%": cost * 100, "ratio_jour/cout": rng / cost,
            "ratio_1h/cout": r.abs().mean() / cost, "autocorr_1h": r.autocorr(1),
            "heures_cotees_%": 100 * len(df) / max(1, (df.index[-1] - df.index[0]).total_seconds() / 3600)}


def main():
    sp = spreads()
    rows = []
    for name, sym in KRAKEN.items():
        try:
            df = kraken_candles(sym)
        except Exception as e:  # noqa: BLE001
            print(f"{sym}: indisponible ({e})"); continue
        cost = 2 * (FEE + sp.get(sym, 0.0005) / 2 + SLIP)
        rows.append({"source": "Kraken PF (12 mois)", "marche": name, "symbole": sym,
                     "volume_24h_M$": sp.get(sym + "_vol", 0) / 1e6, "ecart_%": sp.get(sym, np.nan) * 100,
                     **measure(df, cost)})
    for name, sym in BINANCE.items():
        try:
            base = data.load("1h", start=(2024, 1), end=(2026, 11), sym=sym)
        except Exception as e:  # noqa: BLE001
            print(f"{sym}: indisponible ({e})"); continue
        ks = KRAKEN.get(name, "")
        cost = 2 * (FEE + sp.get(ks, 0.0005) / 2 + SLIP)
        rows.append({"source": "Binance 2024-2026", "marche": name, "symbole": sym, **measure(base, cost)})
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 220)
    print(res.round(3).to_string(index=False))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    res.to_csv(os.path.join(HERE, "results", "EXP14a_marches.csv"), index=False)
    return res


if __name__ == "__main__":
    main()
