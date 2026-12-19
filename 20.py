import asyncio
import time

from common import RUNS


async def worker_a(wait, events):
    events.append("A: начало")
    print(events[-1])
    await wait()
    events.append("A: конец")
    print(events[-1])


async def worker_b(wait, events):
    events.append("B: начало")
    print(events[-1])
    await wait()
    events.append("B: конец")
    print(events[-1])


async def blocking_wait():
    time.sleep(3)


async def nonblocking_wait():
    await asyncio.sleep(3)


async def measure(label, wait, expected):
    print(f"\n{label}")
    times = []
    for _ in range(RUNS):
        events = []
        start = time.perf_counter()
        await asyncio.gather(worker_a(wait, events), worker_b(wait, events))
        times.append(time.perf_counter() - start)
        assert events == expected
    print(f"Порядок: {' → '.join(expected)}")
    print(f"Среднее за {RUNS} запуска: {sum(times) / RUNS:.2f} с")


async def main():
    await measure("time.sleep", blocking_wait, ["A: начало", "A: конец", "B: начало", "B: конец"])
    await measure("asyncio.sleep", nonblocking_wait, ["A: начало", "B: начало", "A: конец", "B: конец"])
    print("time.sleep блокирует поток событийного цикла. await asyncio.sleep отдаёт управление циклу до конца ожидания.")


if __name__ == "__main__":
    asyncio.run(main())
