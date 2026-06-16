import random
import time
from collections import OrderedDict
from typing import Iterable


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache: OrderedDict[tuple[int, int], int] = OrderedDict()

    def get(self, key: tuple[int, int]) -> int:
        if key not in self.cache:
            return -1

        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key: tuple[int, int], value: int) -> None:
        if key in self.cache:
            self.cache.move_to_end(key)

        self.cache[key] = value

        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

    def delete(self, key: tuple[int, int]) -> None:
        self.cache.pop(key, None)

    def keys(self) -> Iterable[tuple[int, int]]:
        return self.cache.keys()


CACHE_CAPACITY = 1000
cache = LRUCache(CACHE_CAPACITY)


def range_sum_no_cache(array: list[int], left: int, right: int) -> int:
    return sum(array[left : right + 1])


def update_no_cache(array: list[int], index: int, value: int) -> None:
    array[index] = value


def range_sum_with_cache(array: list[int], left: int, right: int) -> int:
    key = (left, right)
    cached_sum = cache.get(key)

    if cached_sum != -1:
        return cached_sum

    calculated_sum = sum(array[left : right + 1])
    cache.put(key, calculated_sum)
    return calculated_sum


def update_with_cache(array: list[int], index: int, value: int) -> None:
    array[index] = value

    keys_to_delete = [
        key for key in cache.keys() if key[0] <= index <= key[1]
    ]

    for key in keys_to_delete:
        cache.delete(key)


def make_queries(
    n: int,
    q: int,
    hot_pool: int = 30,
    p_hot: float = 0.95,
    p_update: float = 0.03,
) -> list[tuple[str, int, int]]:
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]

    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))

    return queries


def process_queries_no_cache(
    array: list[int],
    queries: list[tuple[str, int, int]],
) -> int:
    checksum = 0

    for query_type, first, second in queries:
        if query_type == "Range":
            checksum += range_sum_no_cache(array, first, second)
        else:
            update_no_cache(array, first, second)

    return checksum


def process_queries_with_cache(
    array: list[int],
    queries: list[tuple[str, int, int]],
) -> int:
    checksum = 0

    for query_type, first, second in queries:
        if query_type == "Range":
            checksum += range_sum_with_cache(array, first, second)
        else:
            update_with_cache(array, first, second)

    return checksum


def benchmark() -> None:
    random.seed(42)

    n = 100_000
    q = 50_000
    initial_array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    array_no_cache = initial_array.copy()
    start = time.perf_counter()
    checksum_no_cache = process_queries_no_cache(array_no_cache, queries)
    no_cache_time = time.perf_counter() - start

    global cache
    cache = LRUCache(CACHE_CAPACITY)

    array_with_cache = initial_array.copy()
    start = time.perf_counter()
    checksum_with_cache = process_queries_with_cache(array_with_cache, queries)
    cache_time = time.perf_counter() - start

    if checksum_no_cache != checksum_with_cache:
        raise RuntimeError("Результати відрізняються між кешованою та некешованою обробкою")

    speedup = no_cache_time / cache_time if cache_time > 0 else float("inf")

    print(f"Без кешу : {no_cache_time:6.2f} c")
    print(f"LRU-кеш  : {cache_time:6.2f} c  (прискорення x{speedup:.1f})")


if __name__ == "__main__":
    benchmark()
