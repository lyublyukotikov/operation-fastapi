from decimal import Decimal
from typing  import Dict, Tuple
from app.enum import CurrentEnum
import aiohttp

FALLBACK_RATES: Dict[Tuple[str, str], Decimal] = {
    (CurrentEnum.USD, CurrentEnum.RUB): Decimal(str(95.0)), # Примерный курс USD->RUB
    (CurrentEnum.USD, CurrentEnum.EUR): Decimal(str(0.92)), # Примерный курс USD->EUR
    (CurrentEnum.EUR, CurrentEnum.RUB): Decimal(str(103.26)), # Примерный курс EUR->RUB
    (CurrentEnum.RUB, CurrentEnum.USD): Decimal(str(0.0105)), # Примерный курс RUB->USD
    (CurrentEnum.EUR, CurrentEnum.USD): Decimal(str(1.087)),  # Примерный курс EUR->USD
    (CurrentEnum.RUB, CurrentEnum.EUR): Decimal(str(0.0097)),  # Примерный курс RUB->EUR
}

async def get_exchange_rate(base:CurrentEnum, target:CurrentEnum) -> Decimal:
    """"
    Получает курс обмена между двумя валютами

    Args:
        base: Базовая валюта (из которой конвертируем)
        target: Целевая валюта (в которую конвертируем)

    Returns:
        Курс обмена (сколько единиц целевой валюты за одну единицу базовый)
        Если курс не найден - возвращаем 1 (без ковертации)
    """
    url =f"https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@2024-03-06/v1/currencies/{base}.json"

    timeout = aiohttp.ClientTimeout(total=5)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                # отбрасываем любой ответ в exception, если не 200
                response.raise_for_status()
                data =  await response.json()
                base_map = data.get(base, {})
                rate = base_map.get(target)

        if rate is not None and isinstance(rate, (int, float)):
            return Decimal(rate)
        # ошибка чтобы перейти в Exception
        raise KeyError("Rate not found")

    except Exception:
        # Ищем курс в словаре резервных курсов
        # Если курс не найден - возвращаем 1 (без конвертации)
        return FALLBACK_RATES.get((base, target), Decimal(1))
