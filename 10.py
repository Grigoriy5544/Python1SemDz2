import random

from common import benchmark, process_values


def process_chunk(data):
    return min(data), max(data), sum(data)


def combine(results):
    return (
        min(result[0] for result in results),
        max(result[1] for result in results),
        sum(result[2] for result in results),
    )


def main():
    randomizer = random.Random(10)
    data = [randomizer.randint(-1000, 1000) for _ in range(10_000_000)]
    size = len(data) // 4
    chunks = [data[i * size:(i + 1) * size] for i in range(3)]
    chunks.append(data[3 * size:])

    sequential, sequential_time = benchmark(
        "Последовательно", lambda: [process_chunk(chunk) for chunk in chunks]
    )
    parallel, parallel_time = benchmark(
        "Process", lambda: process_values(process_chunk, chunks)
    )

    assert sequential == parallel
    minimum, maximum, total = combine(parallel)
    assert (minimum, maximum, total) == (min(data), max(data), sum(data))
    print(f"Минимум: {minimum} | Максимум: {maximum} | Сумма: {total}")
    print(f"Ускорение: {sequential_time / parallel_time:.2f}×")


if __name__ == "__main__":
    main()
