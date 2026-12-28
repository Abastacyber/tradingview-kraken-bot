"""Panier SIMULÉ gardien + or 50/50, rééquilibré si l'écart dépasse 10 points (décision du 28/12/2026)."""
import calendar
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import gardien_or as GO  # noqa: E402

FEE = 0.004
JAN = calendar.timegm((2027, 1, 5, 12, 0, 0))
FEB = calendar.timegm((2027, 2, 2, 12, 0, 0))


def test_start_is_half_half_net_of_purchase_fee():
    p = GO.new_panier(100, gold_price=3000, fee=FEE, now=JAN)
    vg, vo = GO.values(p, btc_price=50_000, gold_price=3000)
    assert vg == pytest.approx(50) and vo == pytest.approx(50 * (1 - FEE))


def test_no_rebalance_inside_band_or_same_month():
    p = GO.new_panier(100, 3000, FEE, now=JAN)
    assert GO.maybe_rebalance(p, 50_000, 3000 * 1.3, FEE, now=JAN) is None  # même mois : jamais
    assert GO.maybe_rebalance(p, 50_000, 3000 * 1.3, FEE, now=FEB) is None  # or ≈ 56 % : dans la bande


def test_rebalance_gold_to_gardien_in_euros():
    p = GO.new_panier(100, 3000, FEE, now=JAN)
    op = GO.maybe_rebalance(p, 50_000, 3000 * 2.0, FEE, now=FEB)  # or ≈ 67 % → au-delà de 10 points
    assert op["sens"] == "or → gardien" and op["part_or_avant_pct"] > 60
    vg, vo = GO.values(p, 50_000, 6000)
    assert vo / (vg + vo) == pytest.approx(0.5, abs=0.01)
    assert op["frais_eur"] == pytest.approx(op["montant_deplace_eur"] * FEE, abs=0.01)


def test_rebalance_gardien_in_btc_to_gold_sells_part_of_btc():
    p = GO.new_panier(100, 3000, FEE, now=JAN)
    g = p["gardien"]
    g.update({"euros": 0.0, "btc": 50 / 50_000, "en_position": True})  # le gardien a acheté du BTC
    op = GO.maybe_rebalance(p, 50_000 * 2.0, 3000, FEE, now=FEB)  # le BTC a doublé → gardien ≈ 67 %
    assert op["sens"] == "gardien → or" and op["gardien_en_position"] is True
    vg, vo = GO.values(p, 100_000, 3000)
    assert vo / (vg + vo) == pytest.approx(0.5, abs=0.01)
    assert g["btc"] > 0 and g["en_position"]  # le gardien garde le reste de ses BTC


def test_total_value_only_loses_the_fees():
    p = GO.new_panier(100, 3000, FEE, now=JAN)
    before = sum(GO.values(p, 50_000, 6000))
    op = GO.maybe_rebalance(p, 50_000, 6000, FEE, now=FEB)
    after = sum(GO.values(p, 50_000, 6000))
    assert before - after == pytest.approx(op["frais_eur"], abs=0.006)  # frais arrondis au centime


def _app(monkeypatch, tmp_path):
    monkeypatch.setenv("STATE_FILE", str(tmp_path / "s.json"))
    monkeypatch.setenv("GARDIEN_DATA_DIR", str(tmp_path))
    sys.modules.pop("app", None)
    import app as A
    A._gardien_checks.clear()
    return A


def test_tick_creates_panier_and_endpoints(monkeypatch, tmp_path):
    A = _app(monkeypatch, tmp_path)
    from test_gardien import series
    monkeypatch.setattr(A.gardien, "fetch_daily_candles", lambda pair: series([400 - i for i in range(300)]))
    monkeypatch.setattr(A.gardien_sim, "fetch_ticker",
                        lambda pair="XBTEUR": {"prix": 100.0, "ouverture_jour": 100.0, "plus_bas_jour": 99.0})
    entry = A._gardien_tick()
    assert "erreur" not in entry
    assert os.path.exists(os.path.join(str(tmp_path), "gardien_portefeuille_or.json"))
    o = A.app.test_client().get("/gardien/or").get_json()
    assert o["ordres_reels"].startswith("aucun") and o["part_or_pct"] == pytest.approx(50, abs=0.5)
    c = A.app.test_client().get("/gardien/comparaison").get_json()
    assert "panier_gardien_or_50_50" in c
    assert A.GARDIEN_LIVE is False


def test_gold_simulation_error_does_not_break_tick(monkeypatch, tmp_path):
    A = _app(monkeypatch, tmp_path)
    from test_gardien import series
    monkeypatch.setattr(A.gardien, "fetch_daily_candles", lambda pair: series([100 + i for i in range(300)]))
    monkeypatch.setattr(A.gardien_sim, "fetch_ticker",
                        lambda pair="XBTEUR": {"prix": 400.0, "ouverture_jour": 400.0, "plus_bas_jour": 399.0})

    def boom(*a, **k):
        raise RuntimeError("panne or")
    monkeypatch.setattr(A, "_gardien_or_simulate", boom)
    entry = A._gardien_tick()
    assert "erreur" not in entry and entry["position"]
