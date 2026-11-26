"""HTTP GET с тайм-аутом, разбором JSON и ограниченными повторами.

По умолчанию сеть НЕ используется: main() работает с FakeSession.
Сетевой режим включается только явным указанием URL:
    python examples/08_data_network/http_client_demo.py --url https://example.com
"""

from __future__ import annotations

import argparse
import json
import time
from collections.abc import Callable
from typing import Any

import requests


RETRYABLE_STATUSES = {429, 500, 502, 503, 504}


class ResponseFormatError(RuntimeError):
    """Сервер ответил успешно, но тело не является корректным JSON."""


class RetryBudgetExceeded(RuntimeError):
    """Сервер требует паузу длиннее допустимого бюджета повторов."""


def retry_delay(attempt: int, retry_after: str | None, backoff: float) -> float:
    """Не сокращает серверную паузу; использует максимум из Retry-After и backoff."""
    if retry_after is not None:
        try:
            return max(float(retry_after), 0.0)
        except ValueError:
            pass
    return backoff * (2 ** (attempt - 1))


def get_json(
    session: requests.Session,
    url: str,
    *,
    timeout: float = 5.0,
    attempts: int = 3,
    backoff: float = 0.25,
    max_delay: float = 60.0,
    sleep: Callable[[float], None] = time.sleep,
) -> Any:
    """Выполняет только идемпотентный GET и при необходимости повторяет его.

    session передаётся аргументом, поэтому функцию легко проверить локальной
    заглушкой. Параметр sleep также позволяет не ждать в тестах.
    """
    if not 1 <= attempts <= 5:
        raise ValueError("attempts должно быть от 1 до 5")
    if timeout <= 0 or backoff < 0 or max_delay <= 0:
        raise ValueError("timeout и max_delay должны быть положительными, backoff — неотрицательным")
    if not url.lower().startswith(("http://", "https://")):
        raise ValueError("Ожидается URL http:// или https://")

    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        response = None
        try:
            response = session.get(url, timeout=timeout)
        except (requests.Timeout, requests.ConnectionError) as error:
            last_error = error
            if attempt == attempts:
                raise
        else:
            try:
                response.raise_for_status()
            except requests.HTTPError as error:
                last_error = error
                if response.status_code not in RETRYABLE_STATUSES or attempt == attempts:
                    raise
            else:
                try:
                    return response.json()
                except ValueError as error:
                    raise ResponseFormatError("Сервер вернул некорректный JSON") from error

        # До этого места доходят только ошибки, для которых разрешён повтор GET.
        retry_after = response.headers.get("Retry-After") if response is not None else None
        delay = retry_delay(attempt, retry_after, backoff)
        if delay > max_delay:
            raise RetryBudgetExceeded(
                f"Сервер требует паузу {delay:.1f} с, бюджет повторов — {max_delay:.1f} с"
            ) from last_error
        print(f"Повтор {attempt + 1}/{attempts} через {delay:.2f} с")
        sleep(delay)

    raise RuntimeError("HTTP-запрос не выполнен") from last_error


class FakeResponse:
    def __init__(self, status_code: int, payload: dict[str, Any]) -> None:
        self.status_code = status_code
        self._payload = payload
        self.headers: dict[str, str] = {}
        self.reason = "mock"

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}", response=self)

    def json(self) -> dict[str, Any]:
        return self._payload


class FakeSession:
    """Локальная заглушка: первый ответ 503, второй — успешный JSON."""

    def __init__(self) -> None:
        self.calls = 0

    def get(self, url: str, *, timeout: float) -> FakeResponse:
        del url, timeout
        self.calls += 1
        if self.calls == 1:
            return FakeResponse(503, {"error": "service unavailable"})
        return FakeResponse(200, {"items": [1, 2, 3], "source": "mock"})


def main() -> int:
    parser = argparse.ArgumentParser(description="Безопасный пример HTTP GET")
    parser.add_argument("--url", help="Необязательный HTTP(S) URL; без него используется mock")
    parser.add_argument("--timeout", type=float, default=5.0)
    args = parser.parse_args()

    if args.url:
        # Этот блок выполняется только по явному запросу пользователя.
        with requests.Session() as session:
            payload = get_json(session, args.url, timeout=args.timeout)
    else:
        session = FakeSession()
        payload = get_json(session, "https://example.test/api", sleep=lambda _delay: None)
        print(f"Локальный mock: запросов {session.calls}, сеть не использовалась")

    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
