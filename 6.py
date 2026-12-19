from contextlib import nullcontext
import random
import threading
import time

from common import RUNS


class BankAccount:
    def __init__(self, balance: int, use_lock: bool = True) -> None:
        self.balance = balance
        self.lock = threading.Lock()
        self.use_lock = use_lock
        self.journal = []
        self.journal_lock = threading.Lock()

    def deposit(self, amount: int) -> bool:
        return self._apply("Пополнение", amount, amount)

    def withdraw(self, amount: int) -> bool:
        return self._apply("Снятие", amount, -amount)

    def _apply(self, operation: str, amount: int, change: int) -> bool:
        with self.lock if self.use_lock else nullcontext():
            before = self.balance
            accepted = amount > 0 and before + change >= 0
            if accepted:
                time.sleep(0.001)
                self.balance = before + change
            with self.journal_lock:
                self.journal.append((operation, amount, accepted, before, self.balance))
        return accepted


def run_simulation(initial_balance: int = 2000, use_lock: bool = True) -> float:
    account = BankAccount(initial_balance, use_lock)
    operations = [(account.deposit, 500)] * 5
    operations += [(account.withdraw, 700)] * 10
    operations += [(account.withdraw, 300)] * 5
    random.Random(6).shuffle(operations)
    gate = threading.Barrier(len(operations) + 1)

    def worker(operation, amount):
        gate.wait()
        operation(amount)

    threads = [threading.Thread(target=worker, args=operation) for operation in operations]
    start = time.perf_counter()
    for thread in threads:
        thread.start()
    gate.wait()
    for thread in threads:
        thread.join()
    elapsed = time.perf_counter() - start

    expected = initial_balance
    consistent = True
    assert len(account.journal) == len(operations)
    for operation, amount, accepted, before, after in account.journal:
        consistent = consistent and before == expected
        if accepted:
            expected += amount if operation == "Пополнение" else -amount
        consistent = consistent and after == expected and after >= 0
        status = "выполнено" if accepted else "отклонено"
        print(f"{operation} {amount} руб. | {status} | {before} → {after}")

    consistent = consistent and account.balance == expected
    print(f"Фактический баланс: {account.balance} руб. | По журналу: {expected} руб.")
    print(f"Проверка журнала: {'пройдена' if consistent else 'провалена'}")
    if use_lock:
        assert consistent
    return elapsed


if __name__ == "__main__":
    for use_lock in (True, False):
        print("\nС блокировкой" if use_lock else "\nБез блокировки")
        times = [run_simulation(use_lock=use_lock) for _ in range(RUNS)]
        print(f"Среднее время за {RUNS} запуска: {sum(times) / RUNS:.4f} с")
    print("Без защиты баланса обновления из разных потоков могут перезаписать друг друга.")
