"""
ORION LAB — or au comptant XAU/USD (Dukascopy, gratuit), bougies 1 minute agrégées en 1 heure.

Fichiers journaliers « BID_candles_min_1.bi5 » (compressés LZMA) : 1 440 lignes (temps en s, ouverture, clôture, bas, haut en millièmes, volume).
Le mois est numéroté à partir de 0 dans l'adresse. Téléchargement lent et poli (≈ 1 requête / seconde), mis en cache par jour dans lab/data/dukascopy/.

Utilisation : python lab/data_dukascopy.py 2023-10-01 2026-11-30
"""
from __future__ import annotations

import lzma
import os
import struct
import sys
import time
import urllib.request
from datetime import date, timedelta

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "data", "dukascopy", "XAUUSD")
URL = "https://datafeed.dukascopy.com/datafeed/XAUUSD/{y}/{m:02d}/{d:02d}/BID_candles_min_1.bi5"


def _day(dt: date) -> pd.DataFrame | None:
    path = os.path.join(CACHE, f"{dt.isoformat()}.csv")
    if os.path.exists(path):
        df = pd.read_csv(path, index_col=0, parse_dates=True)
        return df if len(df) else None
    raw = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(URL.format(y=dt.year, m=dt.month - 1, d=dt.day), timeout=60) as r:
                raw = r.read()
            break
        except Exception:  # noqa: BLE001 — limitation d'accès ou coupure : on attend puis on réessaie
            time.sleep(5 * (attempt + 1))
    if raw is None:
        return None
    os.makedirs(CACHE, exist_ok=True)
    rows = []
    if raw:
        b = lzma.decompress(raw)
        for i in range(len(b) // 24):
            t, o, c, lo, hi, v = struct.unpack(">i4if", b[i * 24:(i + 1) * 24])
            rows.append((t, o / 1000, hi / 1000, lo / 1000, c / 1000, v))
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close", "volume"])
    start = pd.Timestamp(dt, tz="UTC")
    df.index = start + pd.to_timedelta(df.pop("t"), unit="s")
    df = df[df.volume > 0]          # minutes sans échange (marché fermé) retirées
    df.to_csv(path)
    time.sleep(1.0)
    return df if len(df) else None


def load(start: str, end: str) -> pd.DataFrame:
    d0, d1 = date.fromisoformat(start), date.fromisoformat(end)
    parts = []
    d = d0
    while d <= d1:
        if d.weekday() != 5:        # samedi : marché fermé
            x = _day(d)
            if x is not None:
                parts.append(x)
        d += timedelta(days=1)
    m = pd.concat(parts).sort_index()
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    return m.resample("1h", label="left", closed="left").agg(agg).dropna()


if __name__ == "__main__":
    h = load(sys.argv[1], sys.argv[2])
    print(len(h), h.index[0], h.index[-1])
