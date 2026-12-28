import os
import hmac
import json
import math
import time
import threading
import logging
import uuid

from collections import OrderedDict, deque
from functools import lru_cache
from typing import Any, Dict, List, Tuple, Optional, Callable
from flask import Flask, request, jsonify, send_file
import ccxt

import gardien
import gardien_sim
import gardien_or
import gardien_reconcile
import gardien_live
import notify


# ===== Helpers ENV =====
def env_str(name: str, default: str = "") -> str:
    v = os.getenv(name)
    return v if v not in (None, "") else default

def env_float(name: str, default: float = 0.0) -> float:
    try: return float(env_str(name, str(default)))
    except: return float(default)

def env_int(name: str, default: int = 0) -> int:
    try: return int(float(env_str(name, str(default))))
    except: return int(default)

# ===== ENV =====
LOG_LEVEL              = env_str("LOG_LEVEL", "INFO").upper()
EXCHANGE_NAME          = env_str("EXCHANGE", "kraken").lower()
BASE_SYMBOL            = env_str("BASE_SYMBOL", "BTC").upper()
QUOTE_SYMBOL           = env_str("QUOTE_SYMBOL", "EUR").upper()
SYMBOL_DEFAULT         = f"{BASE_SYMBOL}/{QUOTE_SYMBOL}"
ORDER_TYPE             = env_str("ORDER_TYPE", "market").lower()

FIXED_QUOTE_PER_TRADE  = env_float("FIXED_QUOTE_PER_TRADE", 25.0)
MIN_QUOTE_PER_TRADE    = env_float("MIN_QUOTE_PER_TRADE", 15.0)
FEE_BUFFER_PCT         = env_float("FEE_BUFFER_PCT", 0.002)

BASE_RESERVE           = env_float("BASE_RESERVE", 0.0)
QUOTE_RESERVE          = env_float("QUOTE_RESERVE", 0.0)

RISK_PCT               = env_float("RISK_PCT", 0.02)
MAX_SL_PCT             = env_float("MAX_SL_PCT", 0.05)
BUY_COOL_SEC           = env_int("BUY_COOL_SEC", 300)

DRY_RUN                = env_str("DRY_RUN", "false").lower() in ("1","true","yes")
# Plafond du capital virtuel par trade en DRY_RUN (le solde Kraken réel n'est pas consulté).
DRY_RUN_MAX_QUOTE      = max(0.0, env_float("DRY_RUN_MAX_QUOTE", 100.0))
# BUY/SELL TradingView : désactivés par défaut depuis le passage au gardien journalier (20/11/2026).
WEBHOOK_TRADING_ENABLED = env_str("WEBHOOK_TRADING_ENABLED", "false").lower() in ("1", "true", "yes")
WEBHOOK_SECRET         = env_str("WEBHOOK_SECRET", env_str("WEBHOOK_TOKEN", ""))

TRAILING_ENABLED          = env_str("TRAILING_ENABLED","true").lower() in ("1","true","yes")
TRAIL_ACTIVATE_PCT_CONF2  = env_float("TRAIL_ACTIVATE_PCT_CONF2", 0.004)
TRAIL_GAP_CONF2           = env_float("TRAIL_GAP_CONF2", 0.002)
TRAIL_ACTIVATE_PCT_CONF3  = env_float("TRAIL_ACTIVATE_PCT_CONF3", 0.006)
TRAIL_GAP_CONF3           = env_float("TRAIL_GAP_CONF3", 0.003)

STATE_FILE             = env_str("STATE_FILE", "/tmp/bot_state.json")
RESTORE_ON_START       = env_str("RESTORE_ON_START","true").lower() in ("1","true","yes")

API_KEY                = env_str("KRAKEN_API_KEY", env_str("API_KEY",""))
API_SECRET             = env_str("KRAKEN_API_SECRET", env_str("API_SECRET",""))

KRAKEN_ENV             = env_str("KRAKEN_ENV","mainnet").lower()
KRAKEN_DEFAULT_TYPE    = env_str("KRAKEN_DEFAULT_TYPE","spot").lower()

BUY_SPLIT_CHUNKS       = max(1, env_int("BUY_SPLIT_CHUNKS", 1))
BUY_SPLIT_DELAY_MS     = max(0, env_int("BUY_SPLIT_DELAY_MS", 300))
SELL_SPLIT_CHUNKS      = max(1, env_int("SELL_SPLIT_CHUNKS", 1))

# --- Shorting (margin spot)
ENABLE_SHORTING        = env_str("ENABLE_SHORTING","false").lower() in ("1","true","yes")
MARGIN_LEVERAGE        = max(1, env_int("MARGIN_LEVERAGE", 2))
ALLOW_PAYLOAD_SYMBOL   = env_str("ALLOW_PAYLOAD_SYMBOL","false").lower() in ("1","true","yes")

# ===== ORION Protocol v1 =====
APP_VERSION = env_str("APP_VERSION", "1.0.0-dev")
ORION_PROTOCOL = env_str("ORION_PROTOCOL", "orion-v1")

ALERT_MAX_AGE_SEC = env_int("ALERT_MAX_AGE_SEC", 120)
MIN_CONFIDENCE = env_int("MIN_CONFIDENCE", 60)
MAX_PRICE_DEVIATION_PCT = env_float(
    "MAX_PRICE_DEVIATION_PCT",
    0.005,
)
MAX_SEEN_ALERTS = max(
    100,
    env_int("MAX_SEEN_ALERTS", 2000),
)

# ===== Logs/Flask/State =====
logging.basicConfig(level=getattr(logging, LOG_LEVEL, logging.INFO))
log = logging.getLogger("tv-kraken")
app = Flask(__name__)
app.json.ensure_ascii = False  # afficher €, é… en clair dans les réponses

_state_lock = threading.Lock()
_position_lock = threading.Lock()
_seen_alerts_lock = threading.Lock()
_seen_alerts = OrderedDict()
_state: Dict[str, Any] = {
    "has_position": False,         # True si long ouvert
    "last_buy_ts": 0.0,
    "last_entry_price": 0.0,
    "last_qty": 0.0,
    "position_side": "none",       # "none" | "long" | "short"
    "position_id": None,           # identifiant unique de la position courante
    "symbol": SYMBOL_DEFAULT,
}

def _now() -> float: return time.time()

def _save_state():
    try:
        with _state_lock: tmp = json.dumps(_state)
        with open(STATE_FILE, "w", encoding="utf-8") as f: f.write(tmp)
    except Exception as e:
        log.warning("STATE save error: %s", e)

def _load_state():
    if not RESTORE_ON_START: return
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, "r", encoding="utf-8") as f: data = json.load(f)
            with _state_lock: _state.update(data)
            log.info("STATE restored: %s", json.dumps(_state))
    except Exception as e:
        log.warning("STATE load error: %s", e)

def _with_state(mutator: Callable[[Dict[str, Any]], None]):
    with _state_lock:
        mutator(_state)
        snap = dict(_state)
    _save_state()
    return snap

def _get_state_snapshot() -> Dict[str, Any]:
    with _state_lock:
        return dict(_state)

# ===== Exchange helpers =====
def _assert_env():
    if EXCHANGE_NAME != "kraken":
        raise RuntimeError(f"Exchange non supporté: {EXCHANGE_NAME}")
    if not API_KEY or not API_SECRET:
        raise RuntimeError("KRAKEN_API_KEY / KRAKEN_API_SECRET manquants")

def _normalize_to_ccxt_symbol(s: str) -> str:
    if not s: return SYMBOL_DEFAULT
    s = s.replace("-", "/").upper()
    if "/" not in s:
        for q in ("USDT","USD","USDC","EUR","BTC","ETH"):
            if s.endswith(q):
                s = f"{s[:-len(q)]}/{q}"
                break
        else:
            return SYMBOL_DEFAULT
    base, quote = s.split("/")
    if base == "XBT": base = "BTC"
    return f"{base}/{quote}"

def _maybe_symbol_from_payload(payload_symbol: Optional[str]) -> str:
    if ALLOW_PAYLOAD_SYMBOL and payload_symbol:
        return _normalize_to_ccxt_symbol(payload_symbol)
    return _get_state_snapshot().get("symbol", SYMBOL_DEFAULT)

def _make_exchange():
    _assert_env()
    ex = ccxt.kraken({
        "apiKey": API_KEY,
        "secret": API_SECRET,
        "options": {"defaultType": KRAKEN_DEFAULT_TYPE},
        "enableRateLimit": True,
    })
    if KRAKEN_ENV in ("testnet","sandbox","demo","paper","true","1","yes"):
        try: ex.set_sandbox_mode(True)
        except Exception: pass
    return ex

@lru_cache(maxsize=1)
def _load_markets(ex): return ex.load_markets()

def _amount_step_from_market(
    market: Dict[str, Any],
) -> Optional[float]:

    precision = (
        market.get("precision") or {}
    ).get("amount")

    if precision is not None:
        try:
            precision = float(precision)

            # CCXT peut fournir directement le pas minimal.
            if 0 < precision < 1:
                return precision

            # Compatibilité avec un format exprimé en décimales.
            if precision >= 1:
                return 10 ** (-int(precision))

        except (TypeError, ValueError, OverflowError):
            pass

    info = market.get("info") or {}

    for key in ("lotSz", "lotSize", "qtyStep", "minQty"):
        if key in info:
            try:
                value = float(info[key])
                if value > 0:
                    return value
            except (TypeError, ValueError):
                continue

    return None


def _get_min_trade_info(ex, symbol: str, price: float) -> Tuple[float, float, Optional[float]]:
    markets = _load_markets(ex)
    if symbol not in markets:
        raise RuntimeError(f"Symbole inconnu côté exchange: {symbol}")
    m = markets[symbol]
    limits = m.get("limits") or {}
    min_amount = float((limits.get("amount") or {}).get("min") or 0.0)
    min_cost   = float((limits.get("cost")   or {}).get("min") or 0.0)
    step       = _amount_step_from_market(m)
    if min_amount and price and (min_amount * price) > 200:
        log.warning("Ignoring absurd min_amount=%s (~%.2f %s)", min_amount, min_amount*price, symbol.split("/")[1])
        min_amount = 0.0
    return min_amount, min_cost, step

def _round_floor(value: float, step: float) -> float:
    if not step or step <= 0: return value
    return math.floor(value / step) * step

def _to_exchange_precision(ex, symbol: str, amount: float) -> float:
    try: return float(ex.amount_to_precision(symbol, amount))
    except: return amount

def _compute_base_qty_for_quote(ex, symbol: str, quote_amt: float) -> Tuple[float, float]:
    t = ex.fetch_ticker(symbol)
    price = float(t.get("last") or t.get("close") or t.get("ask") or t.get("bid") or 0.0)
    if price <= 0: raise RuntimeError("Prix invalide (ticker)")
    min_amount, min_cost, step = _get_min_trade_info(ex, symbol, price)
    qty = (quote_amt / price) * (1.0 - FEE_BUFFER_PCT)
    if min_cost and (qty * price) < min_cost: qty = min_cost / price
    if min_amount and qty < min_amount: qty = min_amount
    if step: qty = _round_floor(qty, step)
    if qty <= 0:
        required_quote = max(min_cost, (min_amount or 0)*price) or 0.0
        required_quote *= (1.0 + FEE_BUFFER_PCT)
        raise RuntimeError(f"Montant trop faible. Essaie >= ~{required_quote:.2f} {symbol.split('/')[1]}")
    return qty, price

def _tp_sl_from_confidence(conf: int) -> Tuple[float, float]:
    """
    Paramètres provisoires ORION v1.

    Confidence sur 0-100.
    tp_pct est conservé pour compatibilité, mais n'est pas encore utilisé.
    sl_pct sert uniquement de repli si le stop_price Pine est inutilisable.
    """
    conf = max(0, min(100, int(conf)))
    return 0.008, 0.005


def _trail_params(conf: int) -> Tuple[float, float]:
    """
    Trailing provisoire sur l'échelle ORION 0-100.

    60-84  : profil standard
    85-100 : forte confluence

    Le seuil 85 reste provisoire et devra être calibré par backtest.
    """
    conf = max(0, min(100, int(conf)))

    if conf >= 85:
        return (TRAIL_ACTIVATE_PCT_CONF3, TRAIL_GAP_CONF3)

    return (TRAIL_ACTIVATE_PCT_CONF2, TRAIL_GAP_CONF2)


def _resolve_initial_stop(
    entry_price: float,
    stop_price: Optional[float],
    fallback_sl_pct: float,
) -> Tuple[float, float, str]:
    """
    Détermine le stop initial réellement utilisé.

    Priorité :
      1) stop_price absolu envoyé par Pine s'il reste cohérent avec le VWAP réel ;
      2) fallback historique si le stop Pine devient incohérent après exécution.

    Aucun RISK_PCT n'est appliqué silencieusement au stop Pine.
    MAX_SL_PCT reste le garde-fou maximal.
    """
    fallback_sl_pct = min(max(float(fallback_sl_pct), 0.0), MAX_SL_PCT)
    fallback_stop = entry_price * (1.0 - fallback_sl_pct)

    if entry_price <= 0:
        return fallback_stop, fallback_sl_pct, "fallback_invalid_entry"

    try:
        sp = float(stop_price)
    except (TypeError, ValueError):
        return fallback_stop, fallback_sl_pct, "fallback_missing_stop"

    if not math.isfinite(sp) or sp <= 0 or sp >= entry_price:
        return fallback_stop, fallback_sl_pct, "fallback_incoherent_stop"

    distance_pct = (entry_price - sp) / entry_price

    if distance_pct <= 0 or distance_pct > MAX_SL_PCT:
        return fallback_stop, fallback_sl_pct, "fallback_stop_outside_guard"

    return sp, distance_pct, "pine_stop"


def _position_is_current(position_id: str) -> bool:
    current = _get_state_snapshot()
    return bool(
        current.get("has_position")
        and current.get("position_side") == "long"
        and current.get("position_id") == position_id
    )


def _clear_position_if_current(position_id: str):
    _with_state(lambda s: (
        s.update({
            "has_position": False,
            "position_side": "none",
            "position_id": None,
            "last_qty": 0.0,
        })
        if s.get("position_id") == position_id else None
    ))


# ===== Trailing (long only, simple) =====
def _monitor_trailing(
    symbol: str,
    qty: float,
    entry: float,
    conf: int,
    initial_stop: float,
    position_id: str,
):
    if not TRAILING_ENABLED or qty <= 0:
        return

    ex = _make_exchange()
    activate_pct, gap = _trail_params(conf)
    max_price = entry
    activated = False

    log.info(
        "[TRAIL] start %s qty=%.8f entry=%.2f stop=%.2f conf=%s position_id=%s",
        symbol, qty, entry, initial_stop, conf, position_id,
    )

    while True:
        if not _position_is_current(position_id):
            log.info(
                "[TRAIL] position périmée position_id=%s -> arrêt",
                position_id,
            )
            return

        try:
            t = ex.fetch_ticker(symbol)
            last = float(t.get("last") or t.get("close") or 0.0)

            if last <= 0:
                time.sleep(3)
                continue

            stop_to_use = initial_stop

            if not activated and last >= entry * (1.0 + activate_pct):
                activated = True
                max_price = max(max_price, last)
                log.info("[TRAIL] activated at %.2f", last)

            if activated:
                max_price = max(max_price, last)
                stop_to_use = max(
                    initial_stop,
                    max_price * (1.0 - gap),
                )

            if last <= stop_to_use:
                sell_reason = "initial_sl" if not activated else "trailing_sl"

                with _position_lock:
                    # Re-vérification atomique juste avant tout ordre SELL.
                    if not _position_is_current(position_id):
                        log.info(
                            "[TRAIL] position changée avant SELL position_id=%s -> annulation",
                            position_id,
                        )
                        return

                    try:
                        _, _, step = _get_min_trade_info(ex, symbol, last)
                        q = _round_floor(qty, step) if step else qty
                        q = _to_exchange_precision(ex, symbol, q)

                        if q <= 0:
                            raise RuntimeError("Quantité SELL trailing invalide")

                        if DRY_RUN:
                            log.info(
                                "[TRAIL] DRY_RUN SELL %s qty=%.8f last=%.2f stop=%.2f",
                                sell_reason, q, last, stop_to_use,
                            )
                        else:
                            ex.create_market_sell_order(symbol, q)

                    except Exception as e:
                        # Important : si Kraken refuse l'ordre, l'état reste ouvert.
                        log.exception(
                            "[TRAIL] SELL %s failed position_id=%s: %s",
                            sell_reason, position_id, e,
                        )
                        time.sleep(3)
                        continue

                    # On efface l'état uniquement après succès du SELL
                    # (ou simulation réussie en DRY_RUN).
                    _clear_position_if_current(position_id)

                log.info(
                    "[TRAIL] position closed reason=%s position_id=%s",
                    sell_reason, position_id,
                )
                break

            time.sleep(3)

        except Exception as e:
            log.warning("[TRAIL] error: %s", e)
            time.sleep(3)

    log.info("[TRAIL] finished position_id=%s", position_id)


def _remember_alert(alert_id: str) -> bool:
    """
    Enregistre un identifiant d'alerte.

    Retourne False si l'alerte a déjà été reçue.
    """
    with _seen_alerts_lock:
        if alert_id in _seen_alerts:
            return False

        _seen_alerts[alert_id] = time.time()

        while len(_seen_alerts) > MAX_SEEN_ALERTS:
            _seen_alerts.popitem(last=False)

        return True


def _validate_orion_payload(
    payload: Dict[str, Any],
) -> Tuple[bool, str]:
    """
    Valide un message ORION Protocol v1.

    Retourne :
        (True, "") si le message est valide.
        (False, "raison") si le message doit être refusé.
    """

    # 1. Vérification du protocole
    protocol = str(payload.get("protocol", "")).strip()

    if protocol != ORION_PROTOCOL:
        return False, "invalid_protocol"

    # 2. Vérification du signal
    signal = str(payload.get("signal", "")).strip().upper()

    if signal not in {"BUY", "SELL", "PING"}:
        return False, "invalid_signal"

    # PING est seulement un test de communication.
    # Il n'a pas besoin des informations d'un trade.
    if signal == "PING":
        return True, ""

    # 3. Vérification de l'identifiant unique
    alert_id = str(payload.get("alert_id", "")).strip()

    if not alert_id:
        return False, "missing_alert_id"

    if len(alert_id) > 160:
        return False, "invalid_alert_id"

    # 4. Vérification du symbole
    raw_symbol = str(payload.get("symbol", "")).strip()

    if not raw_symbol:
        return False, "missing_symbol"

    symbol = _normalize_to_ccxt_symbol(raw_symbol)

    if symbol != SYMBOL_DEFAULT:
        return False, "invalid_symbol"

    # 5. Vérification du timeframe
    timeframe = str(payload.get("timeframe", "")).strip()

    if timeframe != "15":
        return False, "invalid_timeframe"

    # 6. Vérification de la confiance
    try:
        confidence = int(payload.get("confidence"))
    except (TypeError, ValueError):
        return False, "invalid_confidence"

    if confidence < 0 or confidence > 100:
        return False, "invalid_confidence"

    if confidence < MIN_CONFIDENCE:
        return False, "confidence_too_low"

    # 7. Vérification du prix TradingView
    try:
        price = float(payload.get("price"))
    except (TypeError, ValueError):
        return False, "invalid_price"

    if not math.isfinite(price) or price <= 0:
        return False, "invalid_price"


    # 8. Vérification de l'heure réelle d'envoi
    try:
        sent_at_ms = int(payload.get("sent_at"))
    except (TypeError, ValueError):
        return False, "invalid_sent_at"

    if sent_at_ms <= 0:
        return False, "invalid_sent_at"

    alert_time_sec = sent_at_ms / 1000.0
    alert_age_sec = time.time() - alert_time_sec

    if alert_age_sec > ALERT_MAX_AGE_SEC:
        return False, "stale_alert"

    # Tolérance de 30 secondes en cas de léger décalage d'horloge.
    if alert_age_sec < -30:
        return False, "future_alert"

    # 9. Vérification du Stop Loss pour un BUY
    if signal == "BUY":
        try:
            stop_price = float(payload.get("stop_price"))
        except (TypeError, ValueError):
            return False, "invalid_stop_price"

        if stop_price <= 0:
            return False, "invalid_stop_price"

        if stop_price >= price:
            return False, "stop_loss_above_entry"

        stop_distance_pct = (price - stop_price) / price

        if stop_distance_pct > MAX_SL_PCT:
            return False, "stop_loss_too_wide"

    return True, ""

# ===== ORION Decision Engine =====
def _orion_decide(
    payload: Dict[str, Any],
) -> Tuple[str, str]:
    """
    Première couche du moteur de décision ORION.

    Retourne :
        ("execute", "reason") -> le trade peut continuer
        ("reject", "reason")  -> le trade doit être refusé
        ("wait", "reason")    -> réservé aux futures décisions ORION

    Cette version reste volontairement prudente.
    Elle prépare l'architecture du futur cerveau ORION
    sans encore remplacer la stratégie TradingView.
    """

    signal = str(
        payload.get("signal", "")
    ).strip().upper()

    confidence = int(
        payload.get("confidence", 0)
    )

    # PING n'est jamais une décision de trading.
    if signal == "PING":
        return "reject", "ping_not_trade"

    # Sécurité supplémentaire.
    if signal not in {"BUY", "SELL"}:
        return "reject", "unsupported_signal"

    # Première règle décisionnelle ORION.
    # Une confiance insuffisante ne doit jamais atteindre Kraken.
    if confidence < MIN_CONFIDENCE:
        return "reject", "confidence_below_orion_threshold"

    # Pour cette première version,
    # ORION autorise le trade après les contrôles précédents.
    return "execute", "orion_v1_pass"

# ===== Routes =====
@app.get("/")
def index():
    return jsonify({"service": "tv-kraken-bot", "status": "ok"}), 200

@app.get("/health")
def health():
    st = _get_state_snapshot()
    return jsonify({
        "status": "ok",
        "service": "orion",
        "version": APP_VERSION,
        "protocol": ORION_PROTOCOL,
        "symbol_default": SYMBOL_DEFAULT,
        "creds_ok": bool(API_KEY and API_SECRET),
        "secret_set": bool(WEBHOOK_SECRET),
        "dry_run": DRY_RUN,
        "shorting": ENABLE_SHORTING,
        "has_position": bool(st["has_position"]),
        "position_id": st.get("position_id"),
        "gardien_stockage_durable": _gardien_storage()["durable"],
        "gardien_mode": "RÉEL (ordres chez Kraken)" if GARDIEN_LIVE else "simulation",
        "notifications_telephone": bool(notify.topic()),
        "gardien_reconciliation": _gardien_reconciliation_public(),
        "gardien_ordres_reels_autorises": gardien_real_orders_allowed()[0],
        "ts": int(time.time())
    }), 200

# ===== ORION GARDIEN v1 — signal journalier (lecture seule) =====
_gardien_cache: Dict[str, Any] = {"ts": 0.0, "data": None}
_gardien_lock = threading.Lock()
GARDIEN_CACHE_SEC = env_int("GARDIEN_CACHE_SEC", 600)


GARDIEN_CLOCK_ENABLED = env_str("GARDIEN_CLOCK_ENABLED", "true").lower() in ("1", "true", "yes")
GARDIEN_CLOCK_SEC = max(60, env_int("GARDIEN_CLOCK_SEC", 3600))
# Étape 4 : dossier de stockage du gardien. Sur Render, pointer vers le disque persistant (ex. /var/data)
# pour que le portefeuille simulé et le journal survivent aux redémarrages. Par défaut /tmp (effacé à chaque déploiement).
GARDIEN_DATA_DIR = env_str("GARDIEN_DATA_DIR", "/tmp")
GARDIEN_CHECKS_FILE = env_str("GARDIEN_CHECKS_FILE", os.path.join(GARDIEN_DATA_DIR, "gardien_verifications.json"))
_gardien_checks: "deque[Dict[str, Any]]" = deque(gardien_sim.load(GARDIEN_CHECKS_FILE) or [], maxlen=200)
_gardien_clock_started = False


def _gardien_refresh() -> Dict[str, Any]:
    """Recalcule le signal à partir des bougies Kraken et met à jour le cache. Aucun ordre."""
    candles = gardien.fetch_daily_candles("XBTEUR")
    data = gardien.compute_signal(candles)
    try:  # information seulement (n'intervient dans aucune décision)
        data["heikin_ashi"] = gardien.heikin_ashi_info(candles)
    except Exception as e:
        data["heikin_ashi"] = {"disponible": False, "erreur": str(e)[:100]}
    data["calcule_a_utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime())
    with _gardien_lock:
        _gardien_cache.update({"ts": time.time(), "data": data, "candles": candles})
    return data


# --- Étape 3 : portefeuille SIMULÉ du gardien (jamais d'ordre réel, même si DRY_RUN=false) ---
GARDIEN_CAPITAL_EUR = max(0.0, env_float("GARDIEN_CAPITAL_EUR", 100.0))  # enveloppe ORION (simulée)
GARDIEN_FEE_PCT = env_float("GARDIEN_FEE_PCT", 0.004)  # ordre limit Kraken Pro palier 1 (maker 0,40 %)
GARDIEN_STOP_ATR_K = env_float("GARDIEN_STOP_ATR_K", gardien.STOP_ATR_K)  # stop suiveur : plus haut − K × ATR14 (EXP06)
GARDIEN_STOP_FEE_PCT = env_float("GARDIEN_STOP_FEE_PCT", 0.008)   # sortie par stop = ordre taker 0,80 %
GARDIEN_STOP_SLIP_PCT = env_float("GARDIEN_STOP_SLIP_PCT", 0.005)  # glissement prudent d'une vente par stop
GARDIEN_STATE_FILE = env_str("GARDIEN_STATE_FILE", os.path.join(GARDIEN_DATA_DIR, "gardien_portefeuille.json"))
# --- Étape 7 : gardien RÉEL. DOUBLE VERROU : DRY_RUN=false ET GARDIEN_REEL=true (réglés par le propriétaire = son GO) ---
GARDIEN_REEL = env_str("GARDIEN_REEL", "false").lower() in ("1", "true", "yes")
GARDIEN_LIVE = (not DRY_RUN) and GARDIEN_REEL
GARDIEN_REEL_STATE_FILE = os.path.join(GARDIEN_DATA_DIR, "gardien_portefeuille_reel.json")
GARDIEN_ACHAT_MAKER_HEURES = env_float("GARDIEN_ACHAT_MAKER_HEURES", 12.0)  # ensuite : ordre immédiat (taker)
GARDIEN_VENTE_MAKER_HEURES = env_float("GARDIEN_VENTE_MAKER_HEURES", 3.0)
_gardien_live_lock = threading.Lock()


def _gardien_live_portfolio() -> Dict[str, Any]:
    pf = gardien_sim.load(GARDIEN_REEL_STATE_FILE)
    return pf if isinstance(pf, dict) else gardien_live.new_live_portfolio(GARDIEN_CAPITAL_EUR)
_gardien_pf_lock = threading.Lock()


def _gardien_portfolio() -> Dict[str, Any]:
    pf = gardien_sim.load(GARDIEN_STATE_FILE)
    if not pf:
        pf = gardien_sim.new_portfolio(GARDIEN_CAPITAL_EUR)
    return pf


def _gardien_simulate(signal: Dict[str, Any], candles: list) -> List[Dict[str, Any]]:
    """Portefeuille simulé, à chaque vérification de l'horloge :
    1) stop de protection : touché pendant un jour clôturé (rattrapage après une panne) ? sinon il est remonté ;
    2) décision du jour clôturé (une seule fois par jour) ;
    3) stop touché pendant le jour en cours (plus bas du jour Kraken) ?"""
    ops: List[Dict[str, Any]] = []
    with _gardien_pf_lock:
        pf = _gardien_portfolio()
        ticker = gardien_sim.fetch_ticker("XBTEUR")
        ops += gardien_sim.process_closed_days(pf, candles, gardien.atr(candles), GARDIEN_STOP_ATR_K,
                                               GARDIEN_STOP_FEE_PCT, GARDIEN_STOP_SLIP_PCT)
        op = gardien_sim.apply_signal(pf, signal, ticker["prix"], GARDIEN_FEE_PCT)
        if op:
            ops.append(op)
        op = gardien_sim.check_intraday(pf, ticker, GARDIEN_STOP_FEE_PCT, GARDIEN_STOP_SLIP_PCT)
        if op:
            ops.append(op)
        gardien_sim.save(GARDIEN_STATE_FILE, pf)
    for op in ops:
        log.warning("[GARDIEN-SIM] %s %s @ %.2f (%.2f EUR)", op["type"], op["jour"], op["prix"], op["montant_eur"])
    return ops


# --- Option A (01/12/2026, EXP12) : variante RAPIDE EMA10/30 + EMA200 en SIMULATION parallèle ---
# Jamais d'ordre réel. Sert à comparer en direct avec le gardien (EMA20/50) avant toute décision du propriétaire.
GARDIEN_RAPIDE_ENABLED = env_str("GARDIEN_RAPIDE_ENABLED", "true").lower() in ("1", "true", "yes")
GARDIEN_RAPIDE_CAPITAL_EUR = max(0.0, env_float("GARDIEN_RAPIDE_CAPITAL_EUR", 100.0))
GARDIEN_RAPIDE_STATE_FILE = os.path.join(GARDIEN_DATA_DIR, "gardien_portefeuille_rapide.json")
_gardien_rapide_lock = threading.Lock()


def _gardien_rapide_portfolio() -> Dict[str, Any]:
    pf = gardien_sim.load(GARDIEN_RAPIDE_STATE_FILE)
    return pf if isinstance(pf, dict) and pf else gardien_sim.new_portfolio(GARDIEN_RAPIDE_CAPITAL_EUR)


def _gardien_rapide_simulate(candles: list) -> List[Dict[str, Any]]:
    """Même mécanique que le portefeuille simulé du gardien (stop 12 ATR, une décision par jour clôturé),
    avec le signal de la variante rapide."""
    sig = gardien.variant_signal(candles)
    ops: List[Dict[str, Any]] = []
    with _gardien_rapide_lock:
        pf = _gardien_rapide_portfolio()
        ticker = gardien_sim.fetch_ticker("XBTEUR")
        ops += gardien_sim.process_closed_days(pf, candles, gardien.atr(candles), GARDIEN_STOP_ATR_K,
                                               GARDIEN_STOP_FEE_PCT, GARDIEN_STOP_SLIP_PCT)
        op = gardien_sim.apply_signal(pf, sig, ticker["prix"], GARDIEN_FEE_PCT)
        if op:
            ops.append(op)
        op = gardien_sim.check_intraday(pf, ticker, GARDIEN_STOP_FEE_PCT, GARDIEN_STOP_SLIP_PCT)
        if op:
            ops.append(op)
        gardien_sim.save(GARDIEN_RAPIDE_STATE_FILE, pf)
    for op in ops:
        log.warning("[GARDIEN-RAPIDE-SIM] %s %s @ %.2f (%.2f EUR)", op["type"], op["jour"], op["prix"], op["montant_eur"])
        notify.send("🧪 Variante rapide (simulation) : " + op["type"].split(" ")[0],
                    f"Jour {op['jour']} à {op['prix']:.0f} €. Simulation seulement : aucun ordre réel.", 2, ["test_tube"])
    return ops


# --- 28/12/2026 (EXP21) : panier GARDIEN + OR 50/50 en SIMULATION parallèle (aucun ordre réel) ---
GARDIEN_OR_ENABLED = env_str("GARDIEN_OR_ENABLED", "true").lower() in ("1", "true", "yes")
GARDIEN_OR_CAPITAL_EUR = max(0.0, env_float("GARDIEN_OR_CAPITAL_EUR", 100.0))
GARDIEN_OR_STATE_FILE = os.path.join(GARDIEN_DATA_DIR, "gardien_portefeuille_or.json")
_gardien_or_lock = threading.Lock()


def _gardien_or_panier(gold_price: Optional[float] = None) -> Optional[Dict[str, Any]]:
    p = gardien_sim.load(GARDIEN_OR_STATE_FILE)
    if isinstance(p, dict) and p.get("gardien"):
        return p
    if gold_price:
        return gardien_or.new_panier(GARDIEN_OR_CAPITAL_EUR, gold_price, GARDIEN_FEE_PCT)
    return None


def _gardien_or_simulate(signal: Dict[str, Any], candles: list) -> List[Dict[str, Any]]:
    """Partie gardien : mêmes règles que le portefeuille simulé du gardien. Partie or : PAXG Kraken.
    Rééquilibrage vérifié une fois par mois (écart > 10 points)."""
    ops: List[Dict[str, Any]] = []
    with _gardien_or_lock:
        gold = gardien_sim.fetch_price("PAXGEUR")
        p = _gardien_or_panier(gold)
        g = p["gardien"]
        ticker = gardien_sim.fetch_ticker("XBTEUR")
        ops += gardien_sim.process_closed_days(g, candles, gardien.atr(candles), GARDIEN_STOP_ATR_K,
                                               GARDIEN_STOP_FEE_PCT, GARDIEN_STOP_SLIP_PCT)
        op = gardien_sim.apply_signal(g, signal, ticker["prix"], GARDIEN_FEE_PCT)
        if op:
            ops.append(op)
        op = gardien_sim.check_intraday(g, ticker, GARDIEN_STOP_FEE_PCT, GARDIEN_STOP_SLIP_PCT)
        if op:
            ops.append(op)
        reb = gardien_or.maybe_rebalance(p, ticker["prix"], gold, GARDIEN_FEE_PCT)
        gardien_sim.save(GARDIEN_OR_STATE_FILE, p)
    if reb:
        ops.append(reb)
        log.warning("[GARDIEN-OR-SIM] rééquilibrage %s : %.2f EUR (part or avant %.1f %%)",
                    reb["sens"], reb["montant_deplace_eur"], reb["part_or_avant_pct"])
        notify.send("🪙 Panier or 50/50 (simulation) : rééquilibrage",
                    f"{reb['sens']} : {reb['montant_deplace_eur']:.2f} € déplacés (l'or pesait {reb['part_or_avant_pct']:.0f} %). "
                    "Simulation seulement : aucun ordre réel.", 2, ["coin"])
    return ops


def _gardien_tick() -> Dict[str, Any]:
    """Une vérification de l'horloge : calcule, compare à la précédente, journalise."""
    previous = _gardien_checks[-1] if _gardien_checks else None
    entry: Dict[str, Any] = {"verifie_a_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime())}
    try:
        data = _gardien_refresh()
        entry.update({"jour_cloture_utc": data["jour_cloture_utc"], "position": data["position_theorique"],
                      "cloture": data["cloture"]})
        if previous and previous.get("position") and previous["position"] != entry["position"]:
            entry["evenement"] = f"CHANGEMENT : {previous['position']} -> {entry['position']}"
            log.warning("[GARDIEN] %s (jour %s)", entry["evenement"], entry["jour_cloture_utc"])
            achat = entry["position"].startswith("ACHETEUR")
            notify.send("📈 Signal du gardien : ACHETEUR" if achat else "📉 Signal du gardien : EN EUROS",
                        f"Clôture du {entry['jour_cloture_utc']} : {entry['cloture']:.0f} €. "
                        + ("ORION achète maintenant (mode réel)." if achat and GARDIEN_LIVE else
                           "ORION vend maintenant (mode réel)." if GARDIEN_LIVE else "Mode simulation : aucun ordre réel."),
                        4, ["chart_with_upwards_trend" if achat else "chart_with_downwards_trend"])
        elif not previous or previous.get("jour_cloture_utc") != entry["jour_cloture_utc"]:
            entry["evenement"] = "nouveau jour clôturé"
            log.info("[GARDIEN] jour %s : %s (clôture %.0f)", entry["jour_cloture_utc"], entry["position"], entry["cloture"])
        ops = _gardien_simulate(data, _gardien_cache["candles"])  # une décision par jour clôturé + stop
        if ops:
            entry["operation_simulee"] = " + ".join(o["type"] for o in ops)
        if GARDIEN_RAPIDE_ENABLED:  # variante rapide (simulation) : une erreur ici ne touche jamais au reste
            try:
                rops = _gardien_rapide_simulate(_gardien_cache["candles"])
                if rops:
                    entry["operation_simulee_rapide"] = " + ".join(o["type"] for o in rops)
            except Exception as e:
                log.warning("[GARDIEN-RAPIDE-SIM] vérification impossible : %s", e)
        if GARDIEN_OR_ENABLED:  # panier or 50/50 (simulation) : une erreur ici ne touche jamais au reste
            try:
                oops = _gardien_or_simulate(data, _gardien_cache["candles"])
                if oops:
                    entry["operation_simulee_or"] = " + ".join(o["type"] for o in oops)
            except Exception as e:
                log.warning("[GARDIEN-OR-SIM] vérification impossible : %s", e)
    except Exception as e:  # Kraken indisponible : on réessaiera à la prochaine vérification
        entry["erreur"] = str(e)[:200]
        log.warning("[GARDIEN] vérification impossible : %s", e)
    _notify_on_change("erreur_signal", "erreur" in entry,
                      "⚠️ ORION ne lit plus les prix Kraken" if "erreur" in entry else "✅ ORION lit de nouveau les prix",
                      entry.get("erreur", "Les vérifications horaires fonctionnent à nouveau."), 4 if "erreur" in entry else 2,
                      ["warning"] if "erreur" in entry else ["white_check_mark"])
    rec = None
    if (GARDIEN_RECONCILE_ENABLED or GARDIEN_LIVE) and API_KEY and API_SECRET:  # réconciliation (lecture seule)
        try:
            rec = _gardien_run_reconciliation()
            entry["reconciliation"] = rec["verdict"]
            bad = [f"{c['controle']} : {gardien_reconcile.public_hint(c)}" for c in rec.get("controles", []) if c["statut"] != "OK"]
            _notify_on_change("reconciliation", rec["verdict"],
                              {"OK": "✅ Compte Kraken vérifié : tout concorde",
                               "ATTENTION": "🟠 Compte Kraken : point à regarder",
                               "BLOQUANT": "🔴 Compte Kraken : BLOQUANT (ORION n'achète plus)"}.get(rec["verdict"], "ORION"),
                              " / ".join(bad) or "Plus aucun problème détecté.",
                              5 if rec["verdict"] == "BLOQUANT" else 3,
                              ["red_circle"] if rec["verdict"] == "BLOQUANT" else None)
        except Exception as e:
            entry["reconciliation"] = "ERREUR"
            log.warning("[GARDIEN] réconciliation impossible : %s", e)
    if GARDIEN_LIVE and rec is not None and "erreur" not in entry:
        _gardien_live_tick(entry, rec)
    _gardien_checks.append(entry)
    try:
        gardien_sim.save(GARDIEN_CHECKS_FILE, list(_gardien_checks))
    except Exception as e:
        log.warning("[GARDIEN] journal non enregistré : %s", e)
    return entry


def _gardien_live_tick(entry: Dict[str, Any], rec: Dict[str, Any]) -> None:
    """Gardien RÉEL : vrais ordres chez Kraken (achat/vente limit, stop posé et remonté).
    Ouvrir une position exige le verrou complet ; se protéger exige seulement un accès Kraken et une position cohérente."""
    bad = {c["controle"].split(" (")[0] for c in rec.get("controles", []) if c["statut"] == "BLOQUANT"}
    can_protect = not ({"Accès Kraken", "Position BTC"} & bad)
    can_open, why = gardien_real_orders_allowed()
    try:
        with _gardien_live_lock:
            pf = _gardien_live_portfolio()
            seen = {(e.get("le_utc"), e.get("detail")) for e in pf.get("evenements", [])}
            candles = _gardien_cache["candles"]
            ops = gardien_live.live_step(
                _make_exchange(), pf, _gardien_cache["data"], candles, gardien.atr(candles), GARDIEN_STOP_ATR_K,
                can_open, can_protect, buy_hours=GARDIEN_ACHAT_MAKER_HEURES, sell_hours=GARDIEN_VENTE_MAKER_HEURES,
                save=lambda p: gardien_sim.save(GARDIEN_REEL_STATE_FILE, p))
            gardien_sim.save(GARDIEN_REEL_STATE_FILE, pf)
        entry["ordres_reels"] = [o["type"] for o in ops] or "aucun"
        if not can_open:
            entry["verrou"] = why
        for o in ops:
            log.warning("[GARDIEN-REEL] %s @ %.2f (%.2f EUR)", o["type"], o["prix"], o.get("montant_eur", 0.0))
            notify.send(*notify.for_operation(o))
        for ev in pf.get("evenements", []):
            if (ev.get("le_utc"), ev.get("detail")) not in seen:
                msg = notify.for_event(ev.get("detail", ""))
                if msg:
                    notify.send(*msg)
        _notify_on_change("erreur_reel", False, "✅ Gardien réel : de nouveau opérationnel", "Plus d'erreur.", 2)
    except Exception as e:
        entry["erreur_reel"] = str(e)[:200]
        log.error("[GARDIEN-REEL] étape impossible : %s", e)
        _notify_on_change("erreur_reel", True, "⚠️ Gardien réel : étape impossible", str(e)[:300], 5, ["warning"])


GARDIEN_NOTIF_FILE = os.path.join(GARDIEN_DATA_DIR, "gardien_notif_etat.json")


def _notify_on_change(key: str, value: Any, title: str, message: str, priority: int = 3, tags=None) -> None:
    """Notifie seulement quand la valeur CHANGE (pas toutes les heures)."""
    try:
        st = gardien_sim.load(GARDIEN_NOTIF_FILE)
        st = st if isinstance(st, dict) else {}
        if st.get(key) == value:
            return
        first = key not in st
        st[key] = value
        gardien_sim.save(GARDIEN_NOTIF_FILE, st)
        if not (first and value in ("OK", False, None)):  # pas de « tout va bien » au tout premier passage
            notify.send(title, message, priority, tags)
    except Exception as e:
        log.warning("[NOTIF] %s", e)


def _gardien_storage() -> Dict[str, Any]:
    durable = gardien_sim.is_durable(GARDIEN_STATE_FILE) and gardien_sim.is_durable(GARDIEN_CHECKS_FILE)
    return {"dossier": GARDIEN_DATA_DIR, "durable": durable,
            "explication": "survit aux redémarrages (disque persistant)" if durable
            else "TEMPORAIRE : effacé à chaque redéploiement (régler GARDIEN_DATA_DIR sur le disque persistant)"}


def _gardien_clock_loop():
    while True:
        _gardien_tick()
        time.sleep(GARDIEN_CLOCK_SEC)


def _start_gardien_clock():
    global _gardien_clock_started
    if GARDIEN_CLOCK_ENABLED and not _gardien_clock_started:
        _gardien_clock_started = True
        threading.Thread(target=_gardien_clock_loop, name="gardien-clock", daemon=True).start()
        if GARDIEN_LIVE:
            notify.send("ORION redémarré (mode RÉEL)", "Le gardien reprend ses vérifications horaires.", 1, ["arrows_counterclockwise"])
        log.info("[GARDIEN] horloge démarrée (toutes les %s s)", GARDIEN_CLOCK_SEC)


@app.get("/gardien/signal")
def gardien_signal():
    """Position théorique du gardien journalier. Ne passe AUCUN ordre."""
    with _gardien_lock:
        fresh = _gardien_cache["data"] and time.time() - _gardien_cache["ts"] < GARDIEN_CACHE_SEC
        if fresh:
            return jsonify(_gardien_cache["data"]), 200
    try:
        return jsonify(_gardien_refresh()), 200
    except Exception as e:
        log.warning("[GARDIEN] signal indisponible: %s", e)
        return jsonify({"error": "signal_indisponible", "detail": str(e)}), 503


@app.get("/gardien/portefeuille")
def gardien_portefeuille():
    """Portefeuille SIMULÉ du gardien : enveloppe, position, opérations, résultat net de frais."""
    with _gardien_pf_lock:
        pf = _gardien_portfolio()
    try:
        price = gardien_sim.fetch_price("XBTEUR")
    except Exception:
        price = None
    out = gardien_sim.summary(pf, price)
    out["frais_par_ordre_pct"] = round(GARDIEN_FEE_PCT * 100, 2)
    out["regle_stop"] = (f"stop suiveur : plus haut depuis l'achat − {GARDIEN_STOP_ATR_K:g} × ATR14 journalier, "
                         f"jamais redescendu ; vente simulée à {GARDIEN_STOP_FEE_PCT * 100:.2f} % de frais "
                         f"+ {GARDIEN_STOP_SLIP_PCT * 100:.2f} % de glissement")
    out["ordres_reels"] = "aucun (simulation)"
    out["stockage"] = _gardien_storage()
    return jsonify(out), 200


@app.get("/gardien/comparaison")
def gardien_comparaison():
    """Comparaison en direct de deux portefeuilles SIMULÉS : gardien (EMA20/50) et variante rapide (EMA10/30)."""
    try:
        price = gardien_sim.fetch_price("XBTEUR")
    except Exception:
        price = None
    with _gardien_pf_lock:
        g = gardien_sim.summary(_gardien_portfolio(), price)
    with _gardien_rapide_lock:
        r = gardien_sim.summary(_gardien_rapide_portfolio(), price)
    candles = _gardien_cache.get("candles")
    try:
        sig_r = gardien.variant_signal(candles) if candles else None
    except Exception:
        sig_r = None

    def short(pf: Dict[str, Any]) -> Dict[str, Any]:
        out = {k: pf.get(k) for k in ("cree_le_utc", "capital_initial_eur", "valeur_actuelle_eur", "resultat_depuis_debut_pct",
                                      "en_position", "prix_entree", "stop_protection", "frais_payes_eur")}
        out.update({"nb_operations": len(pf.get("trades", [])), "dernieres_operations": pf.get("trades", [])[-5:]})
        return out

    return jsonify({
        "a_savoir": ("Portefeuilles SIMULÉS (aucun ordre réel), démarrés à des dates différentes (variante rapide : 01/12/2026, "
                     "panier or 50/50 : 28/12/2026). Le portefeuille RÉEL suit uniquement le gardien EMA20/50."),
        "prix_actuel": round(price, 2) if price else None,
        "gardien_ema20_50": short(g),
        "variante_rapide_ema10_30": dict(short(r), signal=sig_r, active=GARDIEN_RAPIDE_ENABLED),
        "panier_gardien_or_50_50": _gardien_or_public(price),
    }), 200


def _gardien_or_public(btc_price: Optional[float]) -> Dict[str, Any]:
    try:
        gold = gardien_sim.fetch_price("PAXGEUR")
    except Exception:
        gold = None
    with _gardien_or_lock:
        p = _gardien_or_panier()
    if not p:
        return {"active": GARDIEN_OR_ENABLED, "etat": "pas encore démarré (démarre à la prochaine vérification horaire)"}
    out = gardien_or.summary(p, btc_price, gold)
    out["active"] = GARDIEN_OR_ENABLED
    out["ordres_reels"] = "aucun (simulation)"
    return out


@app.get("/gardien/or")
def gardien_or_page():
    """Panier SIMULÉ 50 % gardien BTC + 50 % or (PAXG), rééquilibré si l'écart dépasse 10 points. Aucun ordre réel."""
    try:
        price = gardien_sim.fetch_price("XBTEUR")
    except Exception:
        price = None
    return jsonify(_gardien_or_public(price)), 200


GARDIEN_HISTORY_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "btceur_journalier.csv")


@app.get("/gardien/essai")
def gardien_essai():
    """MODE D'ESSAI (étape 6) : rejoue le VRAI code du gardien (signal + stop + portefeuille) sur une période passée.
    Paramètres (facultatifs) : debut, fin (AAAA-MM-JJ), panne_debut (AAAA-MM-JJ), panne_jours, stop_atr, capital.
    Portefeuille d'essai séparé : ne touche ni au portefeuille simulé en direct, ni à Kraken."""
    q = request.args
    try:
        def _date(name, default=None):
            v = q.get(name, default)
            if v:
                time.strptime(v, "%Y-%m-%d")
            return v
        debut = _date("debut", time.strftime("%Y-%m-%d", time.gmtime(time.time() - 365 * 86400)))
        fin = _date("fin")
        panne_debut = _date("panne_debut")
        panne_jours = max(0, min(60, int(q.get("panne_jours", 7 if panne_debut else 0))))
        k = float(q.get("stop_atr", GARDIEN_STOP_ATR_K))
        capital = float(q.get("capital", GARDIEN_CAPITAL_EUR))
        if not (1 <= k <= 50) or not (1 <= capital <= 1_000_000):
            raise ValueError("stop_atr doit être entre 1 et 50, capital entre 1 et 1 000 000")
    except (ValueError, TypeError) as e:
        return jsonify({"error": "parametres_invalides", "detail": str(e),
                        "exemple": "/gardien/essai?debut=2021-04-01&fin=2021-08-01&panne_debut=2021-05-10&panne_jours=7"}), 400
    try:
        history = gardien_sim.load_history_csv(GARDIEN_HISTORY_CSV)
    except OSError:
        history = []
    try:
        with _gardien_lock:
            live = _gardien_cache.get("candles") if time.time() - _gardien_cache["ts"] < GARDIEN_CACHE_SEC else None
        if not live:
            _gardien_refresh()
            live = _gardien_cache["candles"]
    except Exception:
        live = []  # Kraken indisponible : l'historique du fichier suffit pour les périodes passées
    candles = gardien_sim.merge_history(history, live)
    try:
        out = gardien_sim.trial(candles, debut, fin, capital, GARDIEN_FEE_PCT, k, GARDIEN_STOP_FEE_PCT,
                                GARDIEN_STOP_SLIP_PCT, panne_debut, panne_jours)
    except ValueError as e:
        return jsonify({"error": "essai_impossible", "detail": str(e)}), 400
    out["regle"] = (f"ORION GARDIEN v1 : achat si EMA20 > EMA50 et prix > EMA200, vente si EMA20 < EMA50 (journalier) ; "
                    f"ordres limit {GARDIEN_FEE_PCT * 100:.2f} % ; stop suiveur plus haut − {k:g} × ATR14 "
                    f"(vente {GARDIEN_STOP_FEE_PCT * 100:.2f} % + {GARDIEN_STOP_SLIP_PCT * 100:.2f} % de glissement)")
    out["donnees"] = "historique BTC/EUR 2020-2026 fourni avec le bot (Binance) + bougies Kraken récentes"
    out["ordres"] = "aucun (essai sur le passé)"
    return jsonify(out), 200


@app.get("/gardien/essai/page")
def gardien_essai_page():
    """Page lisible du mode d'essai (résumé, graphique, opérations). Elle interroge /gardien/essai."""
    return send_file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pages", "essai.html"),
                     mimetype="text/html")


GARDIEN_RECONCILE_ENABLED = env_str("GARDIEN_RECONCILE_ENABLED", "true").lower() in ("1", "true", "yes")
GARDIEN_RECONCILE_FILE = env_str("GARDIEN_RECONCILE_FILE", os.path.join(GARDIEN_DATA_DIR, "gardien_reconciliation.json"))
GARDIEN_RECONCILE_MAX_AGE_SEC = env_int("GARDIEN_RECONCILE_MAX_AGE_SEC", 2 * 3600)  # au-delà : trop ancienne


def _gardien_run_reconciliation() -> Dict[str, Any]:
    """Réconciliation ORION ↔ Kraken (lecture seule). Le résultat est enregistré sur le disque : il sert de
    VERROU pour les futurs ordres réels (voir gardien_real_orders_allowed) et il est visible par tous les processus."""
    if GARDIEN_LIVE:
        with _gardien_live_lock:
            pf = _gardien_live_portfolio()
    else:
        with _gardien_pf_lock:
            pf = _gardien_portfolio()
    try:
        ex = _make_exchange()
        balance = ex.fetch_balance()
        orders = ex.fetch_open_orders("BTC/EUR")
        out = gardien_reconcile.reconcile(pf, balance, orders, simulation=not GARDIEN_LIVE)
    except Exception as e:  # droit manquant, clé refusée, réseau
        out = gardien_reconcile.access_error(e)
    out["verifie_a_utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime())
    out["ts"] = time.time()
    try:
        gardien_sim.save(GARDIEN_RECONCILE_FILE, out)
    except Exception as e:
        log.warning("[GARDIEN] réconciliation non enregistrée : %s", e)
    if out["verdict"] != "OK":
        bad = [c["controle"] for c in out["controles"] if c["statut"] != "OK"]
        log.warning("[GARDIEN] réconciliation %s : %s", out["verdict"], " ; ".join(bad))
    return out


def _gardien_reconciliation_public() -> Optional[Dict[str, Any]]:
    """Résumé SANS montants (pour /health et /gardien/journal, pages non protégées)."""
    last = gardien_sim.load(GARDIEN_RECONCILE_FILE)
    if not isinstance(last, dict):
        return None
    return {"verdict": last.get("verdict"), "verifie_a_utc": last.get("verifie_a_utc"),
            "controles_non_ok": [f"{c['controle']} : {c['statut']} — {gardien_reconcile.public_hint(c)}"
                                 for c in last.get("controles", []) if c["statut"] != "OK"],
            "simulation": DRY_RUN}


def gardien_real_orders_allowed(now: Optional[float] = None) -> Tuple[bool, str]:
    """VERROU des futurs ordres réels du gardien (étape 7) : tout ordre réel devra d'abord appeler cette fonction.
    Refus si : simulation (DRY_RUN), aucune réconciliation, réconciliation trop ancienne, ou verdict BLOQUANT."""
    now = time.time() if now is None else now
    if DRY_RUN:
        return False, "simulation (DRY_RUN=true) : aucun ordre réel"
    if not GARDIEN_REEL:
        return False, "gardien réel non activé (GARDIEN_REEL=false) : aucun ordre réel"
    last = gardien_sim.load(GARDIEN_RECONCILE_FILE)
    if not isinstance(last, dict) or "ts" not in last:
        return False, "aucune réconciliation avec Kraken n'a été faite"
    if now - float(last["ts"]) > GARDIEN_RECONCILE_MAX_AGE_SEC:
        return False, "dernière réconciliation trop ancienne"
    if last.get("verdict") == "BLOQUANT":
        bad = [c["controle"] for c in last.get("controles", []) if c["statut"] == "BLOQUANT"]
        return False, "réconciliation BLOQUANTE : " + " ; ".join(bad)
    return True, f"réconciliation {last.get('verdict')} du {last.get('verifie_a_utc')}"


@app.get("/gardien/reconciliation")
def gardien_reconciliation():
    """RÉCONCILIATION (lecture seule) : compare ce qu'ORION croit avoir à ce que Kraken indique (soldes, ordres ouverts).
    Protégée par le mot de passe WEBHOOK_SECRET (?secret=... ou en-tête X-Webhook-Token) : elle affiche des soldes.
    ?derniere=1 : affiche la dernière réconciliation automatique sans interroger Kraken."""
    tok = request.args.get("secret") or request.headers.get("X-Webhook-Token") or ""
    if not WEBHOOK_SECRET or not hmac.compare_digest(str(tok), str(WEBHOOK_SECRET)):
        return jsonify({"error": "unauthorized", "detail": "mot de passe absent ou incorrect : ajouter ?secret=VOTRE_MOT_DE_PASSE (la valeur WEBHOOK_SECRET de Render) à l'adresse"}), 401
    if request.args.get("derniere"):
        last = gardien_sim.load(GARDIEN_RECONCILE_FILE)
        out = last if isinstance(last, dict) else {"verdict": None, "detail": "aucune réconciliation enregistrée"}
    else:
        out = _gardien_run_reconciliation()
    allowed, why = gardien_real_orders_allowed()
    out = dict(out)
    out["ordres_reels_autorises"] = {"autorise": allowed, "raison": why}
    out["automatique"] = (f"au démarrage puis toutes les {GARDIEN_CLOCK_SEC // 60} min" if GARDIEN_RECONCILE_ENABLED
                          else "désactivée (GARDIEN_RECONCILE_ENABLED=false)")
    return jsonify(out), 200


GARDIEN_ORDRE_TEST_AUTORISE = env_str("GARDIEN_ORDRE_TEST_AUTORISE", "false").lower() in ("1", "true", "yes")
GARDIEN_ORDRE_TEST_FILE = os.path.join(GARDIEN_DATA_DIR, "gardien_ordre_test.json")
_ordre_test_lock = threading.Lock()


@app.get("/gardien/ordre-test")
def gardien_ordre_test():
    """ORDRE-TEST (étape 7, préparation). Protégé par WEBHOOK_SECRET.
    mode=validation (défaut) : Kraken examine achat, stop et vente SANS les exécuter — aucun argent ne bouge.
    mode=reel&confirmer=OUI : petit aller-retour réel (≤ 20 €), seulement si GARDIEN_ORDRE_TEST_AUTORISE=true
    sur Render (le GO du propriétaire). Un seul ordre-test réel toutes les 10 minutes (protection contre le double clic)."""
    tok = request.args.get("secret") or request.headers.get("X-Webhook-Token") or ""
    if not WEBHOOK_SECRET or not hmac.compare_digest(str(tok), str(WEBHOOK_SECRET)):
        return jsonify({"error": "unauthorized", "detail": "mot de passe absent ou incorrect : ajouter ?secret=VOTRE_MOT_DE_PASSE"}), 401
    mode = request.args.get("mode", "validation")
    try:
        eur = float(request.args.get("montant", "15"))
    except ValueError:
        return jsonify({"error": "montant invalide"}), 400
    real = mode == "reel"
    if real:
        if not GARDIEN_ORDRE_TEST_AUTORISE:
            return jsonify({"resultat": "REFUSÉ", "detail": "ordre-test réel non autorisé : le propriétaire doit régler "
                            "GARDIEN_ORDRE_TEST_AUTORISE=true sur Render (son GO)"}), 403
        if request.args.get("confirmer") != "OUI":
            return jsonify({"resultat": "REFUSÉ", "detail": "ajouter &confirmer=OUI pour un ordre-test réel"}), 400
    if not _ordre_test_lock.acquire(blocking=False):
        return jsonify({"resultat": "REFUSÉ", "detail": "un ordre-test est déjà en cours"}), 409
    try:
        history = gardien_sim.load(GARDIEN_ORDRE_TEST_FILE) or []
        last_real = max((h.get("ts", 0) for h in history if h.get("reel")), default=0)
        if real and time.time() - last_real < 600:
            return jsonify({"resultat": "REFUSÉ", "detail": "un ordre-test réel a déjà été passé il y a moins de 10 minutes"}), 409
        try:
            ex = _make_exchange()
            out = gardien_live.test_round_trip(ex, eur, real=real)
        except Exception as e:
            out = {"resultat": "ÉCHEC", "detail": gardien_live.explain_kraken_error(e)}
        out.update({"reel": real, "ts": time.time(), "le_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime())})
        history.append(out)
        gardien_sim.save(GARDIEN_ORDRE_TEST_FILE, history[-20:])
        log.warning("[GARDIEN] ordre-test %s : %s", "RÉEL" if real else "validation", out.get("resultat"))
        return jsonify(out), 200
    finally:
        _ordre_test_lock.release()


@app.get("/gardien/portefeuille-reel")
def gardien_portefeuille_reel():
    """Portefeuille RÉEL du gardien (protégé par WEBHOOK_SECRET : montants réels)."""
    tok = request.args.get("secret") or request.headers.get("X-Webhook-Token") or ""
    if not WEBHOOK_SECRET or not hmac.compare_digest(str(tok), str(WEBHOOK_SECRET)):
        return jsonify({"error": "unauthorized", "detail": "mot de passe absent ou incorrect : ajouter ?secret=VOTRE_MOT_DE_PASSE"}), 401
    with _gardien_live_lock:
        pf = _gardien_live_portfolio()
    allowed, why = gardien_real_orders_allowed()
    return jsonify({"mode": "RÉEL" if GARDIEN_LIVE else "inactif (simulation) — activé par DRY_RUN=false ET GARDIEN_REEL=true",
                    "ouverture_de_position_autorisee": allowed, "raison": why, "portefeuille": pf}), 200


@app.get("/gardien/notif-test")
def gardien_notif_test():
    """Envoie une notification d'essai sur le téléphone (protégé par WEBHOOK_SECRET)."""
    tok = request.args.get("secret") or request.headers.get("X-Webhook-Token") or ""
    if not WEBHOOK_SECRET or not hmac.compare_digest(str(tok), str(WEBHOOK_SECRET)):
        return jsonify({"error": "unauthorized", "detail": "mot de passe absent ou incorrect : ajouter ?secret=VOTRE_MOT_DE_PASSE"}), 401
    if not notify.topic():
        return jsonify({"envoye": False, "detail": "NTFY_TOPIC n'est pas réglé sur Render"}), 200
    ok = notify.send("🔔 Test ORION", "Si vous lisez ceci, les notifications d'ORION fonctionnent.", 3, ["bell"], wait=True)
    return jsonify({"envoye": ok, "detail": "notification envoyée" if ok else "ntfy n'a pas accepté l'envoi (voir les journaux)"}), 200


@app.get("/gardien/journal")
def gardien_journal():
    """Décisions des 30 derniers jours + vérifications récentes de l'horloge. Ne passe AUCUN ordre."""
    try:
        with _gardien_lock:
            candles = _gardien_cache.get("candles") if time.time() - _gardien_cache["ts"] < GARDIEN_CACHE_SEC else None
        if not candles:
            _gardien_refresh()
            candles = _gardien_cache["candles"]
        jours = gardien.daily_history(candles, 30)
    except Exception as e:
        return jsonify({"error": "journal_indisponible", "detail": str(e)}), 503
    # Le fichier du disque fait foi : l'horloge peut tourner dans un autre processus gunicorn que celui
    # qui répond à cette page (sa mémoire vive serait alors vide). Repli sur la mémoire si fichier absent.
    saved = gardien_sim.load(GARDIEN_CHECKS_FILE)
    checks = saved if isinstance(saved, list) else list(_gardien_checks)
    return jsonify({
        "horloge": {"active": GARDIEN_CLOCK_ENABLED, "verification_toutes_les_sec": GARDIEN_CLOCK_SEC,
                    "nb_verifications_enregistrees": len(checks)},
        "stockage": _gardien_storage(),
        "reconciliation_kraken": _gardien_reconciliation_public(),
        "dernieres_verifications": checks[-24:][::-1],
        "derniers_jours": jours,
        "ordres": "aucun ordre réel (simulation)",
    }), 200


@app.get("/debug/balances")
def debug_balances():
    try:
        if WEBHOOK_SECRET:
            tok = (request.args.get("secret") or request.headers.get("X-Webhook-Token"))
            if tok != WEBHOOK_SECRET:
                return jsonify({"error": "unauthorized"}), 401
        ex = _make_exchange()
        b = ex.fetch_balance()
        return jsonify({"free": b.get("free", {}), "used": b.get("used", {}), "total": b.get("total", {})}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.post("/webhook")
def webhook():
    with _position_lock:
        try:
            payload = request.get_json(silent=True) or {}
            if WEBHOOK_SECRET:
                tok = (payload.get("secret") or request.args.get("secret")
                       or payload.get("token") or request.args.get("token")
                       or request.headers.get("X-Webhook-Token"))
                if tok != WEBHOOK_SECRET:
                    log.error("Bad secret")
                    return jsonify({"error": "unauthorized"}), 401

            safe = dict(payload); safe.pop("secret", None); safe.pop("token", None)
            log.info("Webhook payload: %s", json.dumps(safe, ensure_ascii=False))
            is_valid, validation_error = _validate_orion_payload(payload)

            if not is_valid:
                log.warning(
                    "ORION payload rejected: %s",
                    validation_error,
                )
                return jsonify({
                    "accepted": False,
                    "decision": "rejected",
                    "reason": validation_error,
                    "protocol_expected": ORION_PROTOCOL,
                }), 400

            signal = str(
                payload.get("signal", "")
            ).strip().upper()

            # PING = simple test de communication.
            # Il ne doit pas être enregistré comme une alerte de trading.
            if signal == "PING":
                return jsonify({
                    "ok": True,
                    "pong": True,
                    "protocol": ORION_PROTOCOL,
                    "ts": int(time.time()),
                }), 200

            # ORION GARDIEN : le signal journalier calculé par ORION est le seul décideur.
            # Les BUY/SELL TradingView sont ignorés tant que WEBHOOK_TRADING_ENABLED=false.
            if not WEBHOOK_TRADING_ENABLED:
                log.info("Webhook %s ignoré : le gardien journalier est le seul décideur", signal)
                return jsonify({
                    "accepted": False,
                    "decision": "ignored",
                    "reason": "webhook_trading_disabled_gardien_mode",
                    "detail": "Les décisions sont prises par le gardien journalier (/gardien/signal).",
                }), 200

            # Protection contre les alertes reçues plusieurs fois.
            alert_id = str(
                payload.get("alert_id", "")
            ).strip()

            if not _remember_alert(alert_id):
                log.warning(
                    "Duplicate ORION alert rejected: %s",
                    alert_id,
                )
                return jsonify({
                    "accepted": False,
                    "decision": "rejected",
                    "reason": "duplicate_alert",
                    "alert_id": alert_id,
                }), 409

            # Sécurité supplémentaire, même si le validateur
            # a déjà vérifié le signal.
            if signal not in {"BUY", "SELL"}:
                return jsonify({
                    "accepted": False,
                    "decision": "rejected",
                    "reason": "invalid_signal",
                    "allowed_signals": ["BUY", "SELL", "PING"],
                }), 400
            # ===== ORION Decision Gate =====
            decision, decision_reason = _orion_decide(payload)

            log.info(
                "ORION decision=%s reason=%s alert_id=%s",
                decision,
                decision_reason,
                alert_id,
            )

            if decision != "execute":
                return jsonify({
                    "accepted": True,
                    "decision": decision,
                    "reason": decision_reason,
                    "alert_id": alert_id,
                }), 200
            symbol = _maybe_symbol_from_payload(
                payload.get("symbol")
            )

            conf = int(
                payload.get("confidence")
                or payload.get("indicators_count")
                or 2
            )
            reason = str(payload.get("reason",""))[:160]
            tp_pct, sl_pct = _tp_sl_from_confidence(conf)

            ex = _make_exchange()
            _load_markets(ex)

            # ============= BUY (open long OR close short) =============
            if signal == "BUY":
                st = _get_state_snapshot()

                # ORION v1 : une seule position LONG suivie à la fois.
                if st.get("has_position") and st.get("position_side") == "long":
                    return jsonify({
                        "ok": False,
                        "skipped": "already_long",
                        "position_id": st.get("position_id"),
                    }), 200

                # Si short ouvert -> BUY ferme le short (quantité connue)
                if st.get("position_side") == "short" and st.get("last_qty", 0) > 0:
                    qty_to_buy = st["last_qty"]
                    qty_to_buy = _to_exchange_precision(ex, symbol, qty_to_buy)
                    if not DRY_RUN: order = ex.create_market_buy_order(symbol, qty_to_buy)
                    else: order = {"dry_run": True, "side":"buy", "qty": qty_to_buy}
                    _with_state(lambda s: s.update({
                        "has_position": False, "position_side": "none",
                        "position_id": None, "last_qty": 0.0,
                    }))
                    return jsonify({"ok": True, "side":"buy-close-short", "symbol": symbol,
                                    "amount": qty_to_buy, "order": order, "confidence": conf,
                                    "reason": reason}), 200

                # Sinon on ouvre un long (comme avant)
                now = _now()
                if _state.get("last_buy_ts", 0) and (now - _state["last_buy_ts"] < BUY_COOL_SEC):
                    wait = BUY_COOL_SEC - (now - _state["last_buy_ts"])
                    return jsonify({"ok": False, "reason":"buy_cooldown",
                                    "cooldown_remaining_sec": int(wait)}), 200

                requested_quote = float(payload.get("quote") or FIXED_QUOTE_PER_TRADE)
                if requested_quote < MIN_QUOTE_PER_TRADE:
                    return jsonify({"error":"sizing_error",
                                    "detail": f"Montant trop faible: min {MIN_QUOTE_PER_TRADE} {QUOTE_SYMBOL}"}), 400

                if DRY_RUN:
                    # Sizing simulé : indépendant du solde EUR réel du compte Kraken.
                    avail_quote = None
                    quote_to_use = min(requested_quote, DRY_RUN_MAX_QUOTE)
                    sizing_source = "dry_run_virtual"
                else:
                    balances = ex.fetch_free_balance()
                    avail_quote = float(balances.get(QUOTE_SYMBOL, 0.0))
                    usable_quote = max(0.0, avail_quote - QUOTE_RESERVE)
                    quote_to_use = min(requested_quote, usable_quote)
                    sizing_source = "kraken_balance"
                if quote_to_use <= 0:
                    return jsonify({"error":"insufficient_quote","available":avail_quote,
                                    "quote_reserve": QUOTE_RESERVE,
                                    "sizing_source": sizing_source}), 400

                log.info(
                    "[SIZING] source=%s requested=%.2f used=%.2f %s",
                    sizing_source, requested_quote, quote_to_use, QUOTE_SYMBOL,
                )

                chunks = max(1, min(BUY_SPLIT_CHUNKS, 10))
                per_chunk_quote = quote_to_use / chunks
                total_qty, vw_cost = 0.0, 0.0
                last_price, orders = 0.0, []
                for i in range(chunks):
                    base_qty, price = _compute_base_qty_for_quote(ex, symbol, per_chunk_quote)
                    last_price = price
                    _, _, step = _get_min_trade_info(ex, symbol, price)
                    if step: base_qty = _round_floor(base_qty, step)
                    base_qty = _to_exchange_precision(ex, symbol, base_qty)
                    if DRY_RUN:
                        fill_price = price
                        order = {"dry_run":True, "side":"buy", "symbol":symbol, "qty":base_qty, "price":fill_price}
                    else:
                        order = ex.create_market_buy_order(symbol, base_qty)
                        fill_price = float(order.get("average") or order.get("price") or price)
                    total_qty += base_qty
                    vw_cost += base_qty * fill_price
                    orders.append(order)
                    if chunks > 1 and BUY_SPLIT_DELAY_MS > 0:
                        time.sleep(BUY_SPLIT_DELAY_MS/1000.0)

                vwap = (vw_cost / total_qty) if total_qty > 0 else last_price
                position_id = uuid.uuid4().hex

                # Stop réel : priorité au stop_price absolu envoyé par Pine.
                # ORION ne le resserre plus silencieusement avec RISK_PCT.
                initial_stop, effective_sl_pct, stop_source = _resolve_initial_stop(
                    vwap,
                    payload.get("stop_price"),
                    sl_pct,
                )

                log.info(
                    "[RISK] stop_source=%s entry=%.2f initial_stop=%.2f sl_pct=%.5f",
                    stop_source, vwap, initial_stop, effective_sl_pct,
                )

                _with_state(lambda s: s.update({
                    "has_position": True,
                    "position_side": "long",
                    "position_id": position_id,
                    "last_buy_ts": _now(),
                    "last_entry_price": vwap,
                    "last_qty": total_qty,
                    "symbol": symbol,
                }))

                if TRAILING_ENABLED and total_qty > 0:
                    threading.Thread(
                        target=_monitor_trailing,
                        args=(symbol, total_qty, vwap, conf, initial_stop, position_id),
                        daemon=True,
                    ).start()

                return jsonify({
                    "ok": True,
                    "side": "buy-open-long",
                    "symbol": symbol,
                    "amount": total_qty,
                    "avg_price": vwap,
                    "orders": orders,
                    "confidence": conf,
                    "reason": reason,
                    "position_id": position_id,
                    "initial_stop": initial_stop,
                    "sl_pct_used": effective_sl_pct,
                    "stop_source": stop_source,
                    "requested_quote": requested_quote,
                    "quote_used": quote_to_use,
                    "sizing_source": sizing_source,
                }), 200

            # ============= SELL (close long OR open short) =============
            if signal == "SELL":

                # En DRY_RUN, fermer d'abord la position longue simulée.
                if DRY_RUN:
                    st = dict(_state)

                    if (
                        st.get("position_side") == "long"
                        and st.get("has_position")
                        and st.get("last_qty", 0) > 0
                    ):
                        qty_to_sell = float(st["last_qty"])
                        order = {
                            "dry_run": True,
                            "side": "sell",
                            "symbol": symbol,
                            "qty": qty_to_sell,
                        }

                        _with_state(lambda s: s.update({
                            "has_position": False,
                            "position_side": "none",
                            "position_id": None,
                            "last_qty": 0.0,
                        }))

                        return jsonify({
                            "ok": True,
                            "side": "sell-close-long",
                            "symbol": symbol,
                            "amount": qty_to_sell,
                            "order": order,
                            "reason": reason,
                        }), 200

                # 1) Fermer uniquement la quantité de la position LONG suivie par ORION.
                st = _get_state_snapshot()
                if (
                    st.get("has_position")
                    and st.get("position_side") == "long"
                    and float(st.get("last_qty", 0.0)) > 0
                ):
                    ticker = ex.fetch_ticker(symbol)
                    price = float(ticker.get("last") or ticker.get("close") or 0.0) or 1.0
                    min_amount, _, step = _get_min_trade_info(ex, symbol, price)

                    qty_to_sell = float(st["last_qty"])
                    if step:
                        qty_to_sell = _round_floor(qty_to_sell, step)
                    qty_to_sell = _to_exchange_precision(ex, symbol, qty_to_sell)

                    if qty_to_sell < max(min_amount, 0.0):
                        return jsonify({
                            "ok": False,
                            "skipped": "tracked_qty_below_minimum",
                            "tracked_qty": st.get("last_qty"),
                            "min_amount": min_amount,
                        }), 200

                    try:
                        if DRY_RUN:
                            order = {
                                "dry_run": True,
                                "side": "sell",
                                "symbol": symbol,
                                "qty": qty_to_sell,
                            }
                        else:
                            order = ex.create_market_sell_order(symbol, qty_to_sell)
                    except Exception as e:
                        log.exception("SELL close long failed: %s", e)
                        return jsonify({
                            "ok": False,
                            "error": "sell_failed",
                            "detail": str(e),
                            "position_id": st.get("position_id"),
                        }), 502

                    _clear_position_if_current(st.get("position_id"))

                    return jsonify({
                        "ok": True,
                        "side": "sell-close-long",
                        "symbol": symbol,
                        "amount": qty_to_sell,
                        "order": order,
                        "reason": reason,
                    }), 200

                # 2) Sinon pas de BTC : ouvrir un short si autorisé
                if not ENABLE_SHORTING:
                    return jsonify({"ok": False, "skipped":"no_base_and_short_disabled"}), 200

                requested_quote = float(payload.get("quote") or FIXED_QUOTE_PER_TRADE)
                if requested_quote < MIN_QUOTE_PER_TRADE:
                    return jsonify({"error":"sizing_error",
                                    "detail": f"Montant trop faible: min {MIN_QUOTE_PER_TRADE} {QUOTE_SYMBOL}"}), 400

                # quantité à vendre (base) calibrée sur le "quote" et le levier
                base_qty, price = _compute_base_qty_for_quote(ex, symbol, requested_quote)
                # avec levier N, Kraken gère la marge; nous vendons "base_qty" et
                # on passe 'leverage' à l'API.
                _, _, step = _get_min_trade_info(ex, symbol, price)
                if step: base_qty = _round_floor(base_qty, step)
                base_qty = _to_exchange_precision(ex, symbol, base_qty)

                params = {"leverage": str(MARGIN_LEVERAGE)} if MARGIN_LEVERAGE else {}
                if DRY_RUN:
                    order = {"dry_run": True, "side":"sell", "symbol":symbol, "qty":base_qty, "leverage": MARGIN_LEVERAGE}
                else:
                    # create_order: type, side, amount, price=None, params={}
                    order = ex.create_order(symbol, "market", "sell", base_qty, None, params)

                short_position_id = uuid.uuid4().hex
                _with_state(lambda s: s.update({
                    "has_position": True,
                    "position_side": "short",
                    "position_id": short_position_id,
                    "last_entry_price": price,
                    "last_qty": base_qty,
                    "symbol": symbol,
                }))
                return jsonify({"ok": True, "side":"sell-open-short", "symbol": symbol,
                                "amount": base_qty, "order": order, "leverage": MARGIN_LEVERAGE,
                                "reason": reason, "position_id": short_position_id}), 200

            return jsonify({"error": f"unknown-signal:{signal}"}), 400

        except Exception as e:
            log.exception("webhook error")
            return jsonify({"error": str(e)}), 500

# ===== Boot =====
_load_state()
_start_gardien_clock()

if __name__ == "__main__":
    port = int(os.getenv("PORT","10000"))
    app.run(host="0.0.0.0", port=port)
