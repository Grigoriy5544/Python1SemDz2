import threading
import time

from common import RUNS

base_time = 0.0
events = []
intervals = {}
lock = threading.Lock()


def record_event(task_name: str, status: str) -> None:
    elapsed = time.perf_counter() - base_time
    with lock:
        events.append((elapsed, task_name, status))
        if status == "START":
            print(f"[{elapsed:.1f} с] {task_name}: начало работы")
            intervals[task_name] = [elapsed, 0.0]
        else:
            print(f"[{elapsed:.1f} с] {task_name}: завершение работы")
            intervals[task_name][1] = elapsed


def task_a() -> None:
    record_event("task_a", "START")
    time.sleep(3)
    record_event("task_a", "END")


def task_b() -> None:
    record_event("task_b", "START")
    time.sleep(5)
    record_event("task_b", "END")


def print_report(title: str, total_time: float) -> None:
    print(f"\n{title}:\n")
    print("Время | task_a | task_b")
    print("------+--------+--------")

    grouped = {}
    for t, task, status in events:
        key = round(t, 1)
        grouped.setdefault(key, {"task_a": "", "task_b": ""})
        grouped[key][task] = status

    for t in sorted(grouped):
        row = grouped[t]
        print(f"{t:5.1f} | {row['task_a']:<6} | {row['task_b']:<6}")

    print("\nДиаграмма:")
    scale = 3.5
    max_bar_len = int(round(total_time * scale)) + 3

    for task in ("task_a", "task_b"):
        start, end = intervals[task]
        offset = int(round(start * scale))
        width = max(1, int(round((end - start) * scale)))
        bar = " " * offset + "[" + "=" * width + "]"
        print(f"{task}: {bar:<{max_bar_len}} {start:.1f} - {end:.1f}")

    print(f"\nОбщее время: {total_time:.1f} сек.\n")
    print("-" * 45)


def run_sequential() -> float:
    global base_time
    events.clear()
    intervals.clear()

    base_time = time.perf_counter()
    task_a()
    task_b()
    total_time = time.perf_counter() - base_time

    assert intervals["task_a"][1] <= intervals["task_b"][0]
    print_report("Последовательное выполнение", total_time)
    return total_time


def run_concurrent() -> float:
    global base_time
    events.clear()
    intervals.clear()

    thread_a = threading.Thread(target=task_a)
    thread_b = threading.Thread(target=task_b)

    base_time = time.perf_counter()
    thread_a.start()
    thread_b.start()

    thread_a.join()
    thread_b.join()
    total_time = time.perf_counter() - base_time

    assert max(start for start, _ in intervals.values()) < min(
        end for _, end in intervals.values()
    )
    print_report("Конкурентное выполнение", total_time)
    return total_time


if __name__ == "__main__":
    sequential = [run_sequential() for _ in range(RUNS)]
    concurrent = [run_concurrent() for _ in range(RUNS)]
    print(f"Среднее за {RUNS} запуска: {sum(sequential) / RUNS:.2f} с и "
          f"{sum(concurrent) / RUNS:.2f} с соответственно.")
    print("При последовательном запуске времена ожидания складываются. В потоках они перекрываются.")
