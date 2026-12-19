import threading
import time

counter = 0
ITERATIONS = 100_000
THREADS_COUNT = 5
EXPECTED_VALUE = ITERATIONS * THREADS_COUNT


def increment() -> None:
    global counter
    for _ in range(ITERATIONS):
        counter += 1


def increment_with_delay() -> None:
    global counter
    for _ in range(ITERATIONS):
        current = counter
        time.sleep(0)
        counter = current + 1


def run_experiment(worker_func, runs: int = 5) -> None:
    global counter
    times = []
    for run in range(1, runs + 1):
        counter = 0
        threads = [
            threading.Thread(target=worker_func) for _ in range(THREADS_COUNT)
        ]

        start_time = time.perf_counter()
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        elapsed = time.perf_counter() - start_time

        times.append(elapsed)
        assert 0 < counter <= EXPECTED_VALUE
        diff = EXPECTED_VALUE - counter
        print(
            f"Запуск {run}: итоговый counter = {counter:,} "
            f"(ожидалось {EXPECTED_VALUE:,}, потеряно {diff:,}) | "
            f"время: {elapsed:.4f} сек."
        )

    print(f"Среднее время: {sum(times) / runs:.4f} с")


if __name__ == "__main__":
    print("=== Эксперимент 1: Без искусственной задержки ===")
    run_experiment(increment, runs=5)

    print("\n=== Эксперимент 2: С искусственной задержкой между чтением и записью ===")
    run_experiment(increment_with_delay, runs=5)
    print("Критическая секция включает чтение, вычисление и запись. Потоки могут прочитать одно значение и перезаписать прибавление друг друга.")
