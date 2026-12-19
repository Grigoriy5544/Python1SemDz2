import asyncio
from concurrent.futures import ThreadPoolExecutor
from threading import Thread
from time import perf_counter, sleep

from common import RUNS, show_timeline

TASKS = tuple(range(1, 11))


def work(number, origin):
    start = perf_counter() - origin
    sleep(2)
    return number, start, perf_counter() - origin


def run_sequential(origin):
    return [work(number, origin) for number in TASKS]


def run_threads(origin):
    results = [None] * len(TASKS)

    def store(index, number):
        results[index] = work(number, origin)

    threads = [
        Thread(target=store, args=(index, number))
        for index, number in enumerate(TASKS)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


def run_pool(origin):
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(work, number, origin) for number in TASKS]
        return [future.result() for future in futures]


async def work_async(number, origin):
    start = perf_counter() - origin
    await asyncio.sleep(2)
    return number, start, perf_counter() - origin


async def run_async(origin):
    return await asyncio.gather(*(work_async(number, origin) for number in TASKS))


def main():
    methods = [
        ("Последовательно", run_sequential),
        ("threading", run_threads),
        ("ThreadPoolExecutor", run_pool),
        ("asyncio", lambda origin: asyncio.run(run_async(origin))),
    ]
    summary = []
    for name, run in methods:
        print(f"\n{name}")
        times = []
        for _ in range(RUNS):
            origin = perf_counter()
            results = run(origin)
            times.append(perf_counter() - origin)
            assert [number for number, _, _ in results] == list(TASKS)
            assert all(0 <= start < end <= times[-1] for _, start, end in results)
        show_timeline(results, times[-1])
        summary.append((name, sum(times) / RUNS))

    print(f"\nСпособ выполнения    | Среднее за {RUNS} запуска")
    for name, average in summary:
        print(f"{name:<20} | {average:.2f} с")

    print("Последовательный запуск подходит для зависимых операций.")
    print("Отдельные потоки перекрывают ожидание блокирующих операций.")
    print("Пул переиспользует потоки и ограничивает число одновременных операций.")
    print("asyncio подходит для большого числа операций с асинхронным вводом-выводом.")


if __name__ == "__main__":
    main()
