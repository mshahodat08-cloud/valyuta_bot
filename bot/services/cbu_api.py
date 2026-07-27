import time
import logging
import aiohttp
from typing import List, Dict, Optional, Any
from bot.config import CBU_API_URL

logger = logging.getLogger(__name__)

class CBUService:
    _cache: Optional[List[Dict[str, Any]]] = None
    _cache_time: float = 0
    _CACHE_TTL: int = 300  # 5 minut kesh

    @classmethod
    async def get_rates(cls, force_refresh: bool = False) -> List[Dict[str, Any]]:
        current_time = time.time()
        if not force_refresh and cls._cache and (current_time - cls._cache_time < cls._CACHE_TTL):
            return cls._cache

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(CBU_API_URL, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        cls._cache = data
                        cls._cache_time = current_time
                        return data
                    else:
                        logger.error(f"CBU API xatosi. Status: {response.status}")
                        return cls._cache or []
        except Exception as e:
            logger.error(f"CBU API ga ulanishda xatolik: {e}")
            return cls._cache or []

    @classmethod
    async def get_popular(cls) -> Dict[str, Dict[str, Any]]:
        """Asosiy mashhur valyutalar: USD, EUR, RUB, CNY, GBP, KZT"""
        rates = await cls.get_rates()
        popular_codes = {"USD", "EUR", "RUB", "CNY", "GBP", "KZT"}
        result = {}
        for item in rates:
            code = item.get("Ccy")
            if code in popular_codes:
                result[code] = item
        return result

    @classmethod
    async def get_by_code(cls, code: str) -> Optional[Dict[str, Any]]:
        rates = await cls.get_rates()
        code_upper = code.upper()
        for item in rates:
            if item.get("Ccy") == code_upper:
                return item
        return None

    @classmethod
    async def search_currency(cls, query: str) -> List[Dict[str, Any]]:
        rates = await cls.get_rates()
        query_lower = query.lower()
        results = []
        for item in rates:
            name = item.get("CcyNm_UZ", "").lower()
            code = item.get("Ccy", "").lower()
            if query_lower in name or query_lower in code:
                results.append(item)
        return results

    @classmethod
    async def get_metals(cls) -> List[Dict[str, Any]]:
        """Qimmatbaho metallar (Oltin, Kumush, Platina, Palladiy kabi XAU, XAG)"""
        rates = await cls.get_rates()
        metal_codes = {"XAU", "XAG", "XPT", "XPD"}
        return [item for item in rates if item.get("Ccy") in metal_codes]
