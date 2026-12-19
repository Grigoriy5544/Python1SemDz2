from common import benchmark, process_values


def calculate(number):
    return sum(value * value for value in range(1, number + 1))


def main():
    numbers = [400_000, 500_000, 600_000, 700_000]
    sequential, sequential_time = benchmark(
        "Последовательно", lambda: [calculate(number) for number in numbers]
    )
    parallel, parallel_time = benchmark(
        "Process", lambda: process_values(calculate, numbers)
    )

    expected = [n * (n + 1) * (2 * n + 1) // 6 for n in numbers]
    assert sequential == parallel == expected
    for number, result in zip(numbers, parallel):
        print(f"1–{number}: {result}")
    print(f"Ускорение: {sequential_time / parallel_time:.2f}×")
    print("Для небольших диапазонов запуск процессов и передача результатов могут занять больше времени, чем сами вычисления.")


if __name__ == "__main__":
    main()
