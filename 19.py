import asyncio


async def worker(number):
    print(f"Задача {number}: выполняется")
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print(f"Задача {number}: отменена")
        raise
    print(f"Задача {number}: завершена")
    return number


async def main():
    tasks = {}
    for number in range(1, 6):
        tasks[number] = asyncio.create_task(worker(number))
        print(f"Задача {number}: создана")

    await asyncio.sleep(3)
    to_cancel = (2, 4)
    for number in to_cancel:
        tasks[number].cancel()

    cancelled = []
    completed = []
    for number, task in tasks.items():
        try:
            completed.append(await task)
        except asyncio.CancelledError:
            assert task.cancelled()
            cancelled.append(number)

    assert cancelled == list(to_cancel) and completed == [1, 3, 5]
    print(f"Завершены: {completed} | Отменены: {cancelled}")
    print("Task.cancel запрашивает отмену через CancelledError. Корутина может освободить ресурсы и передать исключение дальше.")


if __name__ == "__main__":
    asyncio.run(main())
