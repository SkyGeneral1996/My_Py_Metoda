"""Решение упражнения 12B: повторы только для идемпотентного GET."""

from __future__ import annotations

import time
from collections.abc import Callable

import requests


RETRYABLE = {429, 500, 502, 503, 504}


def get_with_retry(
    url: str,
    *,
    attempts: int = 3,
    timeout: float = 5.0,
    backoff: float = 0.5,
    max_delay: float = 60.0,
    sleep: Callable[[float], None] = time.sleep,
) -> dict:
    """Возвращает JSON объекта или повторяет GET после временной ошибки.

    Функция намеренно не принимает method: она всегда выполняет GET,
    поэтому не создаёт опасных повторов создания заказа или оплаты.
    """
    if not 1 <= attempts <= 5:
        raise ValueError("attempts должно быть от 1 до 5")
    if timeout <= 0 or backoff < 0 or max_delay <= 0:
        raise ValueError("timeout и max_delay должны быть положительными, backoff — неотрицательным")
    if not url.startswith(("http://", "https://")):
        raise ValueError("Нужен HTTP(S) URL")

    for attempt in range(1, attempts + 1):
        response = None
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
        except (requests.Timeout, requests.ConnectionError):
            if attempt == attempts:
                raise
        except requests.HTTPError:
            if response.status_code not in RETRYABLE or attempt == attempts:
                raise
        else:
            payload = response.json()
            if not isinstance(payload, dict):
                raise ValueError("Ожидался JSON-объект")
            return payload

        delay = backoff * (2 ** (attempt - 1))
        retry_after = response.headers.get("Retry-After") if response is not None else None
        if retry_after:
            try:
                delay = max(delay, float(retry_after))
            except ValueError:
                pass
        if delay > max_delay:
            raise RuntimeError(
                f"Сервер требует паузу {delay:.1f} с, бюджет повторов — {max_delay:.1f} с"
            )
        sleep(delay)

    raise RuntimeError("Не удалось выполнить запрос")


if __name__ == "__main__":
    print("Импортируйте get_with_retry; сетевой запрос при импорте не выполняется.")
