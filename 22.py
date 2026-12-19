import asyncio
from threading import Thread

from common import benchmark, process_values


def calculate(number):
    total = 0
    for _ in range(3):
        for value in range(1, number + 1):
            square = value * value
            total += square + square * value
    return total


def run_threads(numbers):
    results = [None] * len(numbers)

    def store(index, number):
        results[index] = calculate(number)

    threads = [
        Thread(target=store, args=(index, number))
        for index, number in enumerate(numbers)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


async def calculate_async(number):
    return calculate(number)


async def run_async(numbers):
    return await asyncio.gather(*(calculate_async(number) for number in numbers))


def main():
    numbers = [400_000, 500_000, 600_000, 700_000]
    methods = [
        ("Последовательно", lambda: [calculate(number) for number in numbers]),
        ("threading", lambda: run_threads(numbers)),
        ("multiprocessing", lambda: process_values(calculate, numbers)),
        ("asyncio", lambda: asyncio.run(run_async(numbers))),
    ]
    expected = [
        3 * (n * (n + 1) * (2 * n + 1) // 6 + (n * (n + 1) // 2) ** 2)
        for n in numbers
    ]
    times = []
    for label, run in methods:
        results, elapsed = benchmark(label, run)
        assert results == expected
        times.append(elapsed)
        print(f"Результаты: {results}")

    baseline = times[0]
    for (label, _), elapsed in zip(methods, times):
        print(f"{label}: {baseline / elapsed:.2f}× относительно последовательного запуска")
    print("Отдельные процессы могут выполнять вычисления на нескольких ядрах.")
    print("В обычной сборке CPython GIL ограничивает параллельность Python-кода в потоках.")
    print("asyncio переключается при ожидании, поэтому эти вычисления выполняются по очереди.")
    print("Потоки и корутины подходят для задач, где основное время занимает ввод-вывод.")


if __name__ == "__main__":
    main()
