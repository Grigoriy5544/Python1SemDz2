import multiprocessing
import random


def make_numbers():
    generator = random.Random(13)
    return [generator.randint(-1000, 1000) for _ in range(100)]


def summarize(numbers):
    total = sum(numbers)
    return total, total / len(numbers), min(numbers), max(numbers)


def report(method, stats):
    total, average, minimum, maximum = stats
    print(f"{method} | сумма: {total}, среднее: {average:.2f}, "
          f"минимум: {minimum}, максимум: {maximum}", flush=True)
    assert stats == summarize(make_numbers())


def send_pipe(connection):
    try:
        connection.send(make_numbers())
        if not connection.poll(10):
            raise TimeoutError("Ответ по Pipe не получен")
        report("Pipe", connection.recv())
    finally:
        connection.close()


def receive_pipe(connection):
    try:
        if not connection.poll(10):
            raise TimeoutError("Данные по Pipe не получены")
        connection.send(summarize(connection.recv()))
    finally:
        connection.close()


def send_queue(requests, responses):
    requests.put(make_numbers())
    report("Queue", responses.get(timeout=10))


def receive_queue(requests, responses):
    responses.put(summarize(requests.get(timeout=10)))


def wait_for(processes):
    for process in processes:
        process.join()
    assert all(process.exitcode == 0 for process in processes)


def main():
    first, second = multiprocessing.Pipe()
    processes = [
        multiprocessing.Process(target=send_pipe, args=(first,)),
        multiprocessing.Process(target=receive_pipe, args=(second,)),
    ]
    for process in processes:
        process.start()
    first.close()
    second.close()
    wait_for(processes)

    requests = multiprocessing.Queue()
    responses = multiprocessing.Queue()
    processes = [
        multiprocessing.Process(target=send_queue, args=(requests, responses)),
        multiprocessing.Process(target=receive_queue, args=(requests, responses)),
    ]
    try:
        for process in processes:
            process.start()
        wait_for(processes)
    finally:
        for queue in (requests, responses):
            queue.close()
            queue.join_thread()
    print("У Pipe два конца одного двустороннего канала. С Queue запросы и ответы идут через две очереди.")


if __name__ == "__main__":
    main()
