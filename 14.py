from contextlib import nullcontext
import multiprocessing
from time import sleep

from common import benchmark

INITIAL_BALANCE = 100_000
AMOUNT = 100
OPERATIONS = 100
PROCESSES = 10


def withdraw_many(balance, lock, start, results, index):
    success = 0
    start.wait()
    for _ in range(OPERATIONS):
        with lock if lock is not None else nullcontext():
            before = balance.value
            if before >= AMOUNT:
                sleep(0.0001)
                balance.value = before - AMOUNT
                success += 1
    results[index] = success


def run_experiment(use_lock):
    balance = multiprocessing.Value("i", INITIAL_BALANCE, lock=False)
    lock = multiprocessing.Lock() if use_lock else None
    start = multiprocessing.Event()
    results = multiprocessing.Array("i", PROCESSES, lock=False)
    processes = [
        multiprocessing.Process(
            target=withdraw_many, args=(balance, lock, start, results, index)
        )
        for index in range(PROCESSES)
    ]

    for process in processes:
        process.start()
    start.set()
    for process in processes:
        process.join()
    assert all(process.exitcode == 0 for process in processes)

    successful = sum(results)
    rejected = PROCESSES * OPERATIONS - successful
    expected = INITIAL_BALANCE - AMOUNT * successful
    consistent = balance.value == expected and balance.value >= 0
    if use_lock:
        assert successful == 1000 and rejected == 0 and balance.value == 0
    return successful, rejected, balance.value, expected, consistent


def main():
    for label, use_lock in (("С блокировкой", True), ("Без блокировки", False)):
        result, _ = benchmark(label, lambda: run_experiment(use_lock))
        successful, rejected, balance, expected, consistent = result
        print(f"Успешных: {successful} | Отклонено: {rejected} | Баланс: {balance} руб.")
        print(f"По операциям: {expected} руб. | Совпадение: {'да' if consistent else 'нет'}")
    print("Без блокировки процессы могут одновременно прочитать один баланс и потерять часть списаний.")


if __name__ == "__main__":
    main()
