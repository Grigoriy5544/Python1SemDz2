import asyncio
from time import perf_counter

from common import RUNS
from orders import make_delays, process_order


async def run_orders(delays, concurrent):
    started = []
    finished = []

    async def track(order_id, delay):
        started.append(order_id)
        result = await process_order(order_id, delay)
        finished.append(order_id)
        return result

    start = perf_counter()
    if concurrent:
        results = await asyncio.gather(*(track(order, delay) for order, delay in delays.items()))
    else:
        results = [await track(order, delay) for order, delay in delays.items()]
    elapsed = perf_counter() - start

    assert sorted(started) == sorted(finished) == list(delays)
    assert results == [(order, "обработан") for order in delays]
    if not concurrent:
        assert started == finished
    return results, started, finished, elapsed


async def main():
    delays = make_delays(10)
    for label, concurrent in (("Последовательно", False), ("Конкурентно", True)):
        print(f"\n{label}")
        times = []
        for _ in range(RUNS):
            results, started, finished, elapsed = await run_orders(delays, concurrent)
            times.append(elapsed)
        print(f"Начало: {started}\nЗавершение: {finished}")
        print(f"Результаты: {results}")
        print(f"Среднее за {RUNS} запуска: {sum(times) / RUNS:.2f} с")
    print("Заказы ждут разное время, поэтому начатый позже заказ может завершиться раньше.")


if __name__ == "__main__":
    asyncio.run(main())
