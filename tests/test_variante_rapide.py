"""Option A (01/12/2026) : variante rapide EMA10/30 en simulation parallèle + Heikin Ashi (information)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import gardien  # noqa: E402

DAY = 86400


def ohlc_series(closes, start=1_600_000_000 - 1_600_000_000 % DAY):
    out, prev = [], closes[0]
    for i, c in enumerate(closes):
        o = prev
        out.append((start + i * DAY, float(o), float(max(o, c) * 1.01), float(min(o, c) * 0.99), float(c)))
        prev = c
    return out


REPRISE = [100 + i for i in range(300)] + [400 - 2 * i for i in range(30)] + [340 + 3 * i for i in range(13)]


def test_variant_signal_with_gardien_settings_equals_compute_signal():
    candles = ohlc_series([100 + (i % 37) * 2 + i * 0.3 for i in range(400)])
    v = gardien.variant_signal(candles, gardien.FAST, gardien.SLOW)
    g = gardien.compute_signal(candles)
    assert v["position_theorique"] == g["position_theorique"]
    assert v["ema200"] == g["ema200"]


def test_variant_reacts_faster_than_gardien():
    # hausse, repli (les deux passent en euros), puis reprise : la variante rapide rachète avant le gardien
    candles = ohlc_series(REPRISE)
    v, g = gardien.variant_signal(candles), gardien.compute_signal(candles)
    assert v["position_theorique"] == "ACHETEUR (BTC)"
    assert g["position_theorique"] == "EN EUROS"


def test_heikin_ashi_matches_lab():
    pd = pytest.importorskip("pandas")
    sys.path.insert(0, os.path.join(ROOT, "lab"))
    from exp09_indicateurs_aegis import heikin_ashi as lab_ha
    candles = ohlc_series([100 + (i % 11) * 3 - (i % 4) for i in range(120)])
    df = pd.DataFrame([c[1:] for c in candles], columns=["open", "high", "low", "close"])
    lo, lc, ll = lab_ha(df)
    ours = gardien.heikin_ashi(candles)
    assert [x[0] for x in ours] == pytest.approx(lo.tolist())
    assert [x[1] for x in ours] == pytest.approx(lc.tolist())
    assert [x[2] for x in ours] == pytest.approx(ll.tolist())


def test_heikin_ashi_info_streak():
    up = gardien.heikin_ashi_info(ohlc_series([100 + 2 * i for i in range(30)]))
    assert up["couleur"] == "verte" and up["jours_consecutifs"] >= 20
    down = gardien.heikin_ashi_info(ohlc_series([300 - 2 * i for i in range(30)]))
    assert down["couleur"] == "rouge"
    assert gardien.heikin_ashi_info([(0, 1.0)])["disponible"] is False


def _app(monkeypatch, tmp_path):
    monkeypatch.setenv("STATE_FILE", str(tmp_path / "s.json"))
    monkeypatch.setenv("GARDIEN_DATA_DIR", str(tmp_path))
    sys.modules.pop("app", None)
    import app as A
    A._gardien_checks.clear()
    return A


def test_tick_runs_rapid_simulation_without_touching_real(monkeypatch, tmp_path):
    A = _app(monkeypatch, tmp_path)
    monkeypatch.setattr(A.gardien, "fetch_daily_candles", lambda pair: ohlc_series(REPRISE))
    monkeypatch.setattr(A.gardien_sim, "fetch_ticker",
                        lambda pair="XBTEUR": {"prix": 376.0, "ouverture_jour": 376.0, "plus_bas_jour": 375.0})
    entry = A._gardien_tick()
    assert entry["operation_simulee_rapide"].startswith("ACHAT")  # la variante rapide achète (simulation)
    assert "operation_simulee" not in entry  # le gardien 20/50, lui, reste en euros
    assert A.GARDIEN_LIVE is False
    r = A.app.test_client().get("/gardien/comparaison").get_json()
    assert r["variante_rapide_ema10_30"]["en_position"] is True
    assert r["gardien_ema20_50"]["en_position"] is False
    sig = A.app.test_client().get("/gardien/signal").get_json()
    assert sig["heikin_ashi"]["couleur"] in ("verte", "rouge", "neutre")


def test_rapid_simulation_error_does_not_break_tick(monkeypatch, tmp_path):
    A = _app(monkeypatch, tmp_path)
    monkeypatch.setattr(A.gardien, "fetch_daily_candles", lambda pair: ohlc_series([100 + i for i in range(300)]))
    monkeypatch.setattr(A.gardien_sim, "fetch_ticker",
                        lambda pair="XBTEUR": {"prix": 400.0, "ouverture_jour": 400.0, "plus_bas_jour": 399.0})

    def boom(*a, **k):
        raise RuntimeError("panne variante")
    monkeypatch.setattr(A, "_gardien_rapide_simulate", boom)
    entry = A._gardien_tick()
    assert "erreur" not in entry and entry["position"]
