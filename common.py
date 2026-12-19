from multiprocessing import Process, Queue
from time import perf_counter

RUNS = 3


def benchmark(label, run):
    times = []
    for _ in range(RUNS):
        start = perf_counter()
        result = run()
        times.append(perf_counter() - start)
    average = sum(times) / len(times)
    print(f"{label} | среднее за {RUNS} запуска: {average:.3f} с")
    return result, average


def show_timeline(intervals, elapsed):
    scale = 48 / elapsed
    for name, start, end in intervals:
        offset = round(start * scale)
        width = max(1, round(end * scale) - offset)
        bar = " " * offset + "=" * width
        print(f"{name:>8} |{bar:<48}| {start:.2f}–{end:.2f} с")


def _calculate_in_process(index, function, item, results):
    try:
        value = function(item)
        results.put((index, value, None))
    except Exception as error:
        results.put((index, None, f"{type(error).__name__}: {error}"))


def run_processes(function, items):
    results = Queue()
    processes = [
        Process(target=_calculate_in_process, args=(index, function, item, results))
        for index, item in enumerate(items)
    ]
    started = []
    try:
        for process in processes:
            process.start()
            started.append(process)

        answers = [None] * len(processes)
        for _ in processes:
            index, value, error = results.get(timeout=120)
            answers[index] = (value, error)

        for process in processes:
            process.join()
            if process.exitcode != 0:
                raise RuntimeError(f"Процесс {process.pid} завершился с кодом {process.exitcode}")
        return answers
    finally:
        for process in started:
            if process.is_alive():
                process.terminate()
            process.join()
        results.close()
        results.join_thread()


def process_values(function, items):
    values = []
    for value, error in run_processes(function, items):
        if error is not None:
            raise RuntimeError(error)
        values.append(value)
    return values
