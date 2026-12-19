from collections import Counter
from queue import Queue
from threading import Lock, Thread, current_thread
from time import sleep


def produce(orders, queue):
    for order in orders:
        queue.put(order)
        print(f"Добавлен заказ {order[0]}: {order[1]}, {order[2]} шт.")


def consume(queue, completed, lock):
    while True:
        order = queue.get()
        try:
            if order is None:
                return
            order_id, product, quantity = order
            sleep(0.05)
            with lock:
                completed.append(order)
            print(f"{current_thread().name} обработал заказ {order_id}: {product}, {quantity} шт.")
        finally:
            queue.task_done()


def main():
    batches = [
        [(1, "Чай", 3), (2, "Кофе", 1), (3, "Сахар", 2), (4, "Чашка", 4)],
        [(5, "Рис", 2), (6, "Мука", 1), (7, "Масло", 2), (8, "Соль", 1)],
    ]
    queue = Queue()
    completed = []
    lock = Lock()
    consumers = [
        Thread(target=consume, args=(queue, completed, lock), name=f"Потребитель {i}")
        for i in range(1, 4)
    ]
    producers = [Thread(target=produce, args=(batch, queue)) for batch in batches]

    for thread in consumers + producers:
        thread.start()
    for thread in producers:
        thread.join()

    for _ in consumers:
        queue.put(None)
    queue.join()
    for thread in consumers:
        thread.join()

    assert Counter(completed) == Counter(order for batch in batches for order in batch)
    print(f"Все {len(completed)} заказов обработаны ровно один раз.")
    print("Queue синхронизирует добавление и получение заказов, а join ждёт их обработки.")


if __name__ == "__main__":
    main()
