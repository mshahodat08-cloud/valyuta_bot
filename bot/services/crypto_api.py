import time
import logging
import aiohttp
from typing import Dict, Any, Optional
from bot.services.cbu_api import CBUService

logger = logging.getLogger(__name__)

CRYPTO_MAP = {
    "bitcoin": {"symbol": "BTC", "name": "Bitcoin 🪙"},
    "ethereum": {"symbol": "ETH", "name": "Ethereum 🔷"},
    "the-open-network": {"symbol": "TON", "name": "Toncoin 💎"},
    "tether": {"symbol": "USDT", "name": "Tether USDT 💵"},
    "binancecoin": {"symbol": "BNB", "name": "BNB 🟡"},
    "solana": {"symbol": "SOL", "name": "Solana 🟣"}
}

class CryptoService:
    _cache: Optional[Dict[str, Any]] = None
    _cache_time: float = 0
    _CACHE_TTL: int = 180  # 3 minut

    @classmethod
    async def get_crypto_prices(cls) -> Dict[str, Dict[str, Any]]:
        current_time = time.time()
        if cls._cache and (current_time - cls._cache_time < cls._CACHE_TTL):
            return cls._cache

        ids = ",".join(CRYPTO_MAP.keys())
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies=usd&include_24hr_change=true"

        try:
            async with aiohttp.ClientSession() as session:
                headers = {"User-Agent": "Mozilla/5.0"}
                async with session.get(url, headers=headers, timeout=8) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Get USD to UZS rate for UZS conversion
                        usd_info = await CBUService.get_by_code("USD")
                        usd_to_uzs = float(usd_info["Rate"]) if usd_info else 12700.0

                        result = {}
                        for crypto_id, info in CRYPTO_MAP.items():
                            c_data = data.get(crypto_id, {})
                            price_usd = c_data.get("usd", 0.0)
                            change_24h = c_data.get("usd_24h_change", 0.0)
                            price_uzs = price_usd * usd_to_uzs

                            result[info["symbol"]] = {
                                "id": crypto_id,
                                "name": info["name"],
                                "symbol": info["symbol"],
                                "price_usd": price_usd,
                                "price_uzs": price_uzs,
                                "change_24h": change_24h
                            }
                        cls._cache = result
                        cls._cache_time = current_time
                        return result
        except Exception as e:
            logger.error(f"Crypto API xatoligi: {e}")

        return cls._cache or {}
