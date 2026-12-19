import asyncio
import random


def make_delays(count):
    generator = random.Random(16)
    return {order: generator.uniform(1, 4) for order in range(1, count + 1)}


async def process_order(order_id, delay=None):
    if delay is None:
        delay = random.uniform(1, 4)
    print(f"Заказ {order_id}: начало обработки")
    await asyncio.sleep(delay)
    print(f"Заказ {order_id}: готов")
    return order_id, "обработан"
