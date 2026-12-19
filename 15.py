import asyncio
from time import perf_counter

from common import RUNS, show_timeline


async def task_a(start):
    print("task_a: начало")
    began = perf_counter() - start
    await asyncio.sleep(3)
    print("task_a: завершение")
    return "task_a", began, perf_counter() - start


async def task_b(start):
    print("task_b: начало")
    began = perf_counter() - start
    await asyncio.sleep(5)
    print("task_b: завершение")
    return "task_b", began, perf_counter() - start


async def measure(concurrent):
    times = []
    for _ in range(RUNS):
        start = perf_counter()
        if concurrent:
            intervals = await asyncio.gather(task_a(start), task_b(start))
            assert max(row[1] for row in intervals) < min(row[2] for row in intervals)
        else:
            intervals = [await task_a(start), await task_b(start)]
            assert intervals[0][2] <= intervals[1][1]
        times.append(perf_counter() - start)
    show_timeline(intervals, times[-1])
    print(f"Среднее за {RUNS} запуска: {sum(times) / RUNS:.2f} с")


async def main():
    print("Последовательно")
    await measure(concurrent=False)
    print("\nКонкурентно")
    await measure(concurrent=True)
    print("Как и в задаче 1, ожидания занимают примерно 8 с по очереди и 5 с с перекрытием.")
    print("При await цикл переключается на готовую корутину. Вычисления идут в одном потоке.")


if __name__ == "__main__":
    asyncio.run(main())
