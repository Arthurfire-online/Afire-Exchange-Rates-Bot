import time
from dataclasses import dataclass
from typing import Dict, Tuple

import aiohttp

CBU_JSON_URL = "https://cbu.uz/ru/arkhiv-kursov-valyut/json/"  # официальный JSON :contentReference[oaicite:2]{index=2}

@dataclass
class Cache:
    ts: float = 0
    data: Dict[str, float] | None = None

_cbu_cache = Cache()

async def _fetch_cbu_rates() -> Dict[str, float]:
    """
    Возвращает словарь вида {"USD": 11962.78, "EUR": 13887.59, "RUB": 153.94}
    значения: 1 единица валюты = X сум.
    """
    async with aiohttp.ClientSession() as session:
        async with session.get(CBU_JSON_URL, timeout=15) as r:
            r.raise_for_status()
            payload = await r.json()

    needed = {"USD", "EUR", "RUB"}
    out: Dict[str, float] = {}
    for item in payload:
        code = item.get("Ccy")
        if code in needed:
            rate_str = item.get("Rate")  # строка вроде "11962.78"
            out[code] = float(rate_str)

    if needed - out.keys():
        raise RuntimeError(f"CBU: не найдены валюты: {needed - out.keys()}")

    return out

async def get_cbu_rates_cached(ttl_sec: int = 60) -> Tuple[Dict[str, float], str]:
    now = time.time()
    if _cbu_cache.data and (now - _cbu_cache.ts) < ttl_sec:
        ts_txt = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(_cbu_cache.ts))
        return _cbu_cache.data, ts_txt

    data = await _fetch_cbu_rates()
    _cbu_cache.data = data
    _cbu_cache.ts = now
    ts_txt = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
    return data, ts_txt

async def get_fiat_pair(pair: str) -> Tuple[float, str]:
    """
    pair examples: "usd_rub", "usd_uzs", "usd_eur", "eur_usd", "eur_rub", "eur_uzs", "rub_uzs"
    """
    rates, ts = await get_cbu_rates_cached()
    usd_uzs = rates["USD"]
    eur_uzs = rates["EUR"]
    rub_uzs = rates["RUB"]

    # Формулы через сум:
    # USD/RUB = (USD->UZS) / (RUB->UZS)
    # USD/EUR = (USD->UZS) / (EUR->UZS)
    # EUR/USD = (EUR->UZS) / (USD->UZS)
    # EUR/RUB = (EUR->UZS) / (RUB->UZS)
    # EUR/UZS = EUR->UZS
    # RUB/UZS = RUB->UZS
    if pair == "usd_rub":
        return usd_uzs / rub_uzs, ts
    if pair == "usd_uzs":
        return usd_uzs, ts
    if pair == "usd_eur":
        return usd_uzs / eur_uzs, ts

    if pair == "eur_usd":
        return eur_uzs / usd_uzs, ts
    if pair == "eur_rub":
        return eur_uzs / rub_uzs, ts
    if pair == "eur_uzs":
        return eur_uzs, ts

    if pair == "rub_uzs":
        return rub_uzs, ts

    raise ValueError("Unknown fiat pair")

COINGECKO_SIMPLE_PRICE = "https://api.coingecko.com/api/v3/simple/price"  # /simple/price :contentReference[oaicite:3]{index=3}

async def _fetch_btc_prices() -> Dict[str, float]:
    """
    Возвращает {"usd": ..., "eur": ...} для BTC
    """
    params = {
        "ids": "bitcoin",
        "vs_currencies": "usd,eur",
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(COINGECKO_SIMPLE_PRICE, params=params, timeout=15) as r:
            r.raise_for_status()
            payload = await r.json()

    btc = payload.get("bitcoin", {})
    usd = float(btc["usd"])
    eur = float(btc["eur"])
    return {"usd": usd, "eur": eur}

_btc_cache = Cache()

async def get_btc_cached(ttl_sec: int = 60) -> Tuple[Dict[str, float], str]:
    now = time.time()
    if _btc_cache.data and (now - _btc_cache.ts) < ttl_sec:
        ts_txt = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(_btc_cache.ts))
        return _btc_cache.data, ts_txt
    data = await _fetch_btc_prices()
    _btc_cache.data = data
    _btc_cache.ts = now
    ts_txt = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(now))
    return data, ts_txt

async def get_crypto_pair(pair: str) -> Tuple[float, str]:
    """
    pair: btc_usd / btc_eur / btc_uzs
    """
    btc, ts_crypto = await get_btc_cached()
    if pair == "btc_usd":
        return btc["usd"], ts_crypto
    if pair == "btc_eur":
        return btc["eur"], ts_crypto
    if pair == "btc_uzs":
        # BTC->UZS = BTC->USD * USD->UZS (USD->UZS берем у ЦБ)
        cbu, ts_cbu = await get_cbu_rates_cached()
        usd_uzs = cbu["USD"]
        # время покажем самое “позднее” из двух
        ts = ts_crypto if ts_crypto >= ts_cbu else ts_cbu
        return btc["usd"] * usd_uzs, ts

    raise ValueError("Unknown crypto pair")
