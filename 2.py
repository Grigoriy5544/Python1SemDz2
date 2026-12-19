from concurrent.futures import ThreadPoolExecutor
import threading
import time

FILE_DURATIONS = [0.6, 0.4, 0.8, 0.5, 0.7, 0.3, 0.9, 0.4, 0.6, 0.5]

state_lock = threading.Lock()
active_downloads = 0
max_concurrent_downloads = 0


def reset_metrics() -> None:
    global active_downloads, max_concurrent_downloads
    with state_lock:
        active_downloads = 0
        max_concurrent_downloads = 0


def download_file(file_number: int, verbose: bool = True) -> tuple[str, float]:
    global active_downloads, max_concurrent_downloads
    filename = f"file_{file_number:02d}.dat"
    duration = FILE_DURATIONS[file_number - 1]

    with state_lock:
        active_downloads += 1
        if active_downloads > max_concurrent_downloads:
            max_concurrent_downloads = active_downloads
        if verbose:
            print(
                f"[Старт] {filename} (активных загрузок: {active_downloads})"
            )

    start_time = time.perf_counter()
    time.sleep(duration)
    elapsed = time.perf_counter() - start_time

    with state_lock:
        active_downloads -= 1
        if verbose:
            print(f"[Готово] {filename} загружен за {elapsed:.2f} сек.")

    return filename, elapsed


def run_sequential(
    verbose: bool = True,
) -> tuple[float, list[tuple[str, float]], int]:
    reset_metrics()
    results = []

    start_time = time.perf_counter()
    for i in range(1, len(FILE_DURATIONS) + 1):
        results.append(download_file(i, verbose=verbose))
    total_time = time.perf_counter() - start_time

    return total_time, results, max_concurrent_downloads


def run_threading(
    verbose: bool = True,
) -> tuple[float, list[tuple[str, float]], int]:
    reset_metrics()
    count = len(FILE_DURATIONS)
    results: list[tuple[str, float] | None] = [None] * count
    threads = []

    def worker(index: int) -> None:
        results[index] = download_file(index + 1, verbose=verbose)

    start_time = time.perf_counter()
    for i in range(count):
        thread = threading.Thread(target=worker, args=(i,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()
    total_time = time.perf_counter() - start_time

    completed = [result for result in results if result is not None]
    return total_time, completed, max_concurrent_downloads


def run_thread_pool(
    max_workers: int = 3, verbose: bool = True
) -> tuple[float, list[tuple[str, float]], int]:
    reset_metrics()
    count = len(FILE_DURATIONS)

    start_time = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(download_file, i, verbose=verbose)
            for i in range(1, count + 1)
        ]
        results = [future.result() for future in futures]
    total_time = time.perf_counter() - start_time

    return total_time, results, max_concurrent_downloads


def verify_results(results: list[tuple[str, float]]) -> None:
    expected_names = [
        f"file_{i:02d}.dat" for i in range(1, len(FILE_DURATIONS) + 1)
    ]
    actual_names = [name for name, _ in results]
    assert (
        actual_names == expected_names
    ), "Ошибка: список загруженных файлов неполный"


def benchmark(name: str, runner, limit: int, runs: int = 3) -> None:
    print(f"=== {name} ===")
    first_time, results, max_concurrent = runner(verbose=True)
    verify_results(results)
    peaks = [max_concurrent]

    times = [first_time]
    for _ in range(runs - 1):
        t, res, peak = runner(verbose=False)
        peaks.append(peak)
        verify_results(res)
        times.append(t)

    assert all(1 <= peak <= limit for peak in peaks)
    avg_time = sum(times) / len(times)

    print("\nРезультаты загрузки:")
    for filename, duration in results:
        print(f"  {filename}: {duration:.2f} сек.")

    print(f"Максимум одновременных загрузок: {max(peaks)}")
    print(
        f"Время выполнения (1-й запуск): {first_time:.2f} сек. | Среднее за {runs} запуска: {avg_time:.2f} сек.\n"
    )


if __name__ == "__main__":
    benchmark("1. Последовательная загрузка", run_sequential, limit=1)
    benchmark("2. Загрузка через threading.Thread", run_threading, limit=len(FILE_DURATIONS))
    benchmark(
        "3. Загрузка через ThreadPoolExecutor (max_workers=3)",
        run_thread_pool,
        limit=3,
    )
    print("Пул выполняет до трёх загрузок одновременно. Остальные ждут свободного потока.")
