import threading
import time

counter = 0
lock = threading.Lock()

ITERATIONS = 100_000
THREADS_COUNT = 5
EXPECTED_VALUE = ITERATIONS * THREADS_COUNT


def increment_without_lock() -> None:
    global counter
    for _ in range(ITERATIONS):
        counter += 1


def increment_with_lock() -> None:
    global counter
    for _ in range(ITERATIONS):
        with lock:
            counter += 1


def run_benchmark(
    name: str, worker_func, runs: int = 5, assert_exact: bool = False
) -> float:
    global counter
    print(f"=== {name} ===")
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

        if assert_exact:
            assert (
                counter == EXPECTED_VALUE
            ), f"Ожидалось {EXPECTED_VALUE}, получено {counter}"

        print(
            f"Запуск {run}: counter = {counter:,} "
            f"(ожидалось {EXPECTED_VALUE:,}) | время: {elapsed:.4f} сек."
        )

    avg_time = sum(times) / len(times)
    print(f"Среднее время выполнения за {runs} запусков: {avg_time:.4f} сек.\n")
    return avg_time


if __name__ == "__main__":
    avg_no_lock = run_benchmark(
        "Без блокировки (без синхронизации)",
        increment_without_lock,
        runs=5,
        assert_exact=False,
    )
    avg_with_lock = run_benchmark(
        "С блокировкой threading.Lock (with lock)",
        increment_with_lock,
        runs=5,
        assert_exact=True,
    )

    slowdown = avg_with_lock / avg_no_lock if avg_no_lock > 0 else 0.0
    print(
        f"Итог: версия с Lock даёт отношение времени {slowdown:.1f} к версии без Lock. "
        f"Точный результат {EXPECTED_VALUE:,}."
    )
    print("Lock защищает чтение, прибавление и запись счётчика как единую операцию.")
