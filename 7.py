import multiprocessing
import threading


class BankAccount:
    def __init__(self, balance: int, lock=None) -> None:
        self.balance = balance
        self.lock = threading.RLock() if lock is None else lock

    def get_balance(self) -> int:
        with self.lock:
            return self.balance

    def withdraw(self, amount: int) -> bool:
        with self.lock:
            if not 0 < amount <= self.balance:
                return False
            self.balance -= amount
            return True

    def withdraw_with_report(self, amount: int) -> tuple[bool, int]:
        with self.lock:
            accepted = self.withdraw(amount)
            balance = self.get_balance()
            status = "снято" if accepted else "отклонено"
            print(f"{amount} руб. | {status} | остаток: {balance} руб.", flush=True)
            return accepted, balance


def try_regular_lock(entered):
    account = BankAccount(1000, threading.Lock())
    entered.set()
    account.withdraw_with_report(250)


def main():
    account = BankAccount(1000)
    reports = []
    threads = [
        threading.Thread(target=lambda: reports.append(account.withdraw_with_report(250)))
        for _ in range(5)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert sorted(reports) == [(False, 0), (True, 0), (True, 250), (True, 500), (True, 750)]

    entered = multiprocessing.Event()
    demo = multiprocessing.Process(target=try_regular_lock, args=(entered,))
    demo.start()
    try:
        assert entered.wait(5), "Демонстрационный процесс не запустился"
        demo.join(timeout=0.25)
        assert demo.is_alive(), "Ожидалась блокировка"
        print("Lock: поток уже держит блокировку и останавливается при повторном входе.")
        print("RLock разрешает одному потоку повторный захват при вложенных вызовах.")
    finally:
        if demo.is_alive():
            demo.terminate()
        demo.join()


if __name__ == "__main__":
    main()
