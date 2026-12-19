from contextlib import nullcontext

from common import RUNS
import threading
import time


class BankAccount:

    def __init__(self, balance: int, use_lock: bool = True) -> None:
        self.balance = balance
        self.lock = threading.Lock()
        self.use_lock = use_lock
        self.successful_ops = 0
        self.rejected_ops = 0

    def withdraw(self, amount: int, thread_name: str | None = None) -> bool:
        thread_name = thread_name or threading.current_thread().name
        guard = self.lock if self.use_lock else nullcontext()

        with guard:
            if 0 < amount <= self.balance:

                time.sleep(0.001)
                self.balance -= amount
                self.successful_ops += 1
                print(
                    f"[{thread_name}] Успешно снято {amount} руб. | "
                    f"Остаток: {self.balance} руб."
                )
                return True
            else:
                self.rejected_ops += 1
                print(
                    f"[{thread_name}] Отклонено (недостаточно средств для снятия {amount} руб.) | "
                    f"Остаток: {self.balance} руб."
                )
                return False


def run_experiment(title: str, use_lock: bool) -> float:
    initial_balance = 10_000
    withdraw_amount = 1_000
    threads_count = 20

    print(f"=== {title} ===")
    account = BankAccount(balance=initial_balance, use_lock=use_lock)
    threads = [
        threading.Thread(
            target=account.withdraw,
            args=(withdraw_amount, f"Поток-{i:02d}"),
        )
        for i in range(1, threads_count + 1)
    ]

    start_time = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start_time

    expected_balance = (
        initial_balance - account.successful_ops * withdraw_amount
    )

    print("\n--- Итоги эксперимента ---")
    print(f"Начальный баланс:      {initial_balance} руб.")
    print(f"Успешных операций:     {account.successful_ops}")
    print(f"Отклонённых операций:  {account.rejected_ops}")
    print(f"Итоговый баланс:       {account.balance} руб.")
    print(f"Время выполнения:      {elapsed:.4f} сек.")

    assert account.successful_ops + account.rejected_ops == threads_count
    if use_lock:
        assert account.balance >= 0, "Ошибка: баланс стал отрицательным!"
        assert (
            account.balance == expected_balance
        ), f"Ошибка: баланс {account.balance} не соответствует числу успешных операций ({expected_balance})!"
        assert (
            account.successful_ops == 10 and account.rejected_ops == 10
        ), "Ошибка: ожидалось ровно 10 успешных и 10 отклонённых операций!"
        print("Проверка корректности пройдена успешно.\n")
    else:
        consistent = account.balance >= 0 and account.balance == expected_balance
        print(f"Проверка баланса: {'пройдена' if consistent else 'провалена'}\n")
    return elapsed


if __name__ == "__main__":
    for use_lock in (False, True):
        title = "С блокировкой" if use_lock else "Без блокировки"
        times = [run_experiment(title, use_lock) for _ in range(RUNS)]
        print(f"Среднее время за {RUNS} запуска: {sum(times) / RUNS:.4f} с\n")
