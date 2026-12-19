from concurrent.futures import ProcessPoolExecutor

from common import benchmark

ITERATIONS = 1000


def simulate(locality):
    name, population, infected = locality
    for _ in range(ITERATIONS):
        remaining = population - infected
        infected += remaining // 100
    return name, infected


def run_parallel(localities):
    with ProcessPoolExecutor(max_workers=4) as executor:
        return list(executor.map(simulate, localities, chunksize=4))


def main():
    localities = [
        (f"Пункт {index}", 1500 + index * 75, 5 + index % 20)
        for index in range(1, 257)
    ]
    measurements = []
    for count in (32, 128, 256):
        batch = localities[:count]
        print(f"\nНаселённых пунктов: {count}")
        sequential, sequential_time = benchmark(
            "Последовательно", lambda: [simulate(place) for place in batch]
        )
        parallel, parallel_time = benchmark("ProcessPoolExecutor", lambda: run_parallel(batch))
        assert sequential == parallel
        for (_, population, initial), (_, final) in zip(batch, parallel):
            assert initial <= final <= population
        measurements.append((sequential_time, parallel_time))
        print(f"Итог по всем пунктам: {sum(final for _, final in parallel)}")
        print(f"Пример: {parallel[0][0]}, итоговое количество: {parallel[0][1]}")

    first_sequential, first_parallel = measurements[0]
    last_sequential, last_parallel = measurements[-1]
    print(f"При росте с 32 до 256 пунктов время изменилось в "
          f"{last_sequential / first_sequential:.2f}× последовательно и "
          f"в {last_parallel / first_parallel:.2f}× для пула.")


if __name__ == "__main__":
    main()
