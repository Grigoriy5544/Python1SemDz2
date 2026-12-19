import asyncio
from time import perf_counter

from common import RUNS
from orders import make_delays, process_order


async def run_orders(delays, limit):
    semaphore = asyncio.Semaphore(limit)
    active = 0
    peak = 0

    async def limited(order_id, delay):
        nonlocal active, peak
        async with semaphore:
            active += 1
            peak = max(peak, active)
            print(f"Активных заказов: {active}")
            try:
                return await process_order(order_id, delay)
            finally:
                active -= 1

    start = perf_counter()
    results = await asyncio.gather(*(limited(order, delay) for order, delay in delays.items()))
    elapsed = perf_counter() - start
    assert active == 0 and 1 <= peak <= limit
    assert results == [(order, "обработан") for order in delays]
    return peak, elapsed


async def main():
    delays = make_delays(15)
    for limit in (1, 3, 5, 15):
        print(f"\nЛимит: {limit}")
        counts = []
        times = []
        for _ in range(RUNS):
            peak, elapsed = await run_orders(delays, limit)
            counts.append(peak)
            times.append(elapsed)
        print(f"Пик: {max(counts)} | Среднее за {RUNS} запуска: {sum(times) / RUNS:.2f} с")
    print("Семафор выдаёт ограниченное число разрешений. Остальные корутины ждут освобождения разрешения.")


if __name__ == "__main__":
    asyncio.run(main())
