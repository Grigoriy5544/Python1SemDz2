from concurrent.futures import ProcessPoolExecutor
from math import factorial

from common import benchmark, run_processes


def calculate_factorial(number):
    return factorial(number)


def capture(function, *args):
    try:
        return function(*args), None
    except Exception as error:
        return None, f"{type(error).__name__}: {error}"


def run_pool(numbers):
    with ProcessPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(calculate_factorial, number) for number in numbers]
        return [capture(future.result) for future in futures]


def main():
    numbers = list(range(1000, 3000, 100))
    sequential, sequential_time = benchmark(
        "Последовательно",
        lambda: [capture(calculate_factorial, number) for number in numbers],
    )
    parallel, process_time = benchmark(
        "Отдельный процесс для каждого числа",
        lambda: run_processes(calculate_factorial, numbers),
    )
    pooled, pool_time = benchmark("Пул из четырёх процессов", lambda: run_pool(numbers))

    assert sequential == parallel == pooled
    for number, (value, error) in zip(numbers, pooled):
        if error is not None:
            print(f"{number}!: {error}")
        else:
            hexadecimal = format(value, "x")
            print(f"{number}!: 0x{hexadecimal[:12]}…{hexadecimal[-12:]} ({value.bit_length()} бит)")

    invalid_number = -1
    failure = capture(calculate_factorial, invalid_number)
    assert failure[1] is not None
    assert run_processes(calculate_factorial, [invalid_number]) == [failure]
    assert run_pool([invalid_number]) == [failure]
    print(f"Проверка обработки ошибки для {invalid_number}: {failure[1]}")
    print(f"Последовательно / пул: {sequential_time / pool_time:.2f}×")
    print(f"Отдельные процессы / пул: {process_time / pool_time:.2f}×")
    print("Пул повторно использует четыре рабочих процесса для двадцати вычислений.")


if __name__ == "__main__":
    main()
