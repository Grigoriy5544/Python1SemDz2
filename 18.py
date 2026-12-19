import asyncio
import random
from time import perf_counter

from common import RUNS


async def fetch_data(source_id, delay=None, fails=None):
    if delay is None:
        delay = random.uniform(1, 5)
    if fails is None:
        fails = random.random() < 0.25
    print(f"Источник {source_id}: запрос отправлен")
    await asyncio.sleep(delay)
    if fails:
        raise RuntimeError("Источник недоступен")
    return source_id, f"Данные источника {source_id}"


async def run_requests(inputs, limit):
    semaphore = asyncio.Semaphore(limit)
    active = 0
    peak = 0

    async def limited(source_id, delay, fails):
        nonlocal active, peak
        async with semaphore:
            active += 1
            peak = max(peak, active)
            try:
                return await fetch_data(source_id, delay, fails)
            finally:
                active -= 1

    start = perf_counter()
    results = await asyncio.gather(
        *(limited(source, *settings) for source, settings in inputs.items()),
        return_exceptions=True,
    )
    elapsed = perf_counter() - start

    successes = []
    failures = []
    for (source, (_, should_fail)), result in zip(inputs.items(), results):
        if isinstance(result, RuntimeError):
            assert should_fail
            failures.append((source, str(result)))
        else:
            assert not should_fail and result == (source, f"Данные источника {source}")
            successes.append(result)
    assert active == 0 and 1 <= peak <= limit
    assert len(successes) + len(failures) == len(inputs)
    return successes, failures, peak, elapsed


async def main():
    generator = random.Random(18)
    inputs = {
        source: (generator.uniform(1, 5), generator.random() < 0.25)
        for source in range(1, 11)
    }
    for label, limit in (("Без ограничения", len(inputs)), ("Лимит 4", 4)):
        print(f"\n{label}")
        times = []
        for _ in range(RUNS):
            successes, failures, peak, elapsed = await run_requests(inputs, limit)
            times.append(elapsed)
        print(f"Успешные запросы: {successes}")
        print(f"Ошибки: {failures}")
        print(f"Пик: {peak} | Среднее за {RUNS} запуска: {sum(times) / RUNS:.2f} с")


if __name__ == "__main__":
    asyncio.run(main())
