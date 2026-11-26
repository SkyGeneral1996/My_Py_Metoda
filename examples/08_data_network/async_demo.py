"""asyncio.to_thread и gather без сети.

Запуск:
    python examples/08_data_network/async_demo.py
"""

from __future__ import annotations

import asyncio
import time


def blocking_sum(name: str, count: int, pause: float = 0.01) -> tuple[str, int]:
    """Блокирующая работа, которую нельзя выполнять в потоке event loop."""
    total = 0
    for number in range(count):
        time.sleep(pause)
        total += number
    return name, total


async def calculate_all() -> list[tuple[str, int]]:
    jobs = [
        asyncio.to_thread(blocking_sum, "A", 20),
        asyncio.to_thread(blocking_sum, "B", 30),
        asyncio.to_thread(blocking_sum, "C", 25),
    ]
    # gather запускает корутины конкурентно и сохраняет порядок результатов.
    return await asyncio.gather(*jobs)


async def cancellation_demo() -> None:
    async def worker() -> str:
        await asyncio.to_thread(time.sleep, 1.0)
        return "Поток завершил работу"

    task = asyncio.create_task(worker())
    await asyncio.sleep(0.05)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("Задача отменена: event loop не ждал завершения потока")
        print("Важно: уже запущенный системный поток может продолжить работу")


async def main() -> None:
    started = time.perf_counter()
    results = await calculate_all()
    elapsed = time.perf_counter() - started
    print(f"Результаты: {results}")
    print(f"Параллельная имитация заняла {elapsed:.2f} с")
    await cancellation_demo()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Прервано пользователем")
