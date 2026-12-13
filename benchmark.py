import time
import gc
import string
import random
import statistics
import tracemalloc

from algorithms import (
    aho_corasick,
    boyer_moore_horspool,
    brute_force,
    knuth_morris_pratt,
    rabin_karp_poly,
    rabin_karp_sum,
    suffix_array_search,
    z_function,
)

ALGORITHMS = {
    "brute_force": ("Брутфорс", brute_force),
    "aho_corasick": ("Ахо-Корасик", aho_corasick),
    "rabin_karp_poly": ("Рабин-Карп (полином.)", rabin_karp_poly),
    "rabin_karp_sum": ("Рабин-Карп (сумма)", rabin_karp_sum),
    "kmp": ("Кнут-Моррис-Пратт", knuth_morris_pratt),
    "bmh": ("Бойер-Мур-Хорспул", boyer_moore_horspool),
    "z_func": ("Z-функция", z_function),
    "suffix_array": ("Суффиксный массив", suffix_array_search),
}


def generate_datasets(scale=1.0):
    """Генерирует тестовые наборы строк и подстрок"""
    random.seed(42)
    datasets = []

    n_std = max(100, int(100000 * scale))
    n_worst = max(100, int(30000 * scale))
    n_col = max(100, int(20000 * scale))

    rand_text = "".join(random.choices(string.ascii_lowercase, k=n_std))
    rand_pat = rand_text[n_std // 2: n_std // 2 + 15]
    datasets.append((f"Случайный текст ({n_std}), паттерн 15", rand_text, rand_pat))

    dna_text = "".join(random.choices("ACGT", k=n_std))
    dna_pat = dna_text[n_std // 2: n_std // 2 + 50]
    datasets.append((f"ДНК-текст ({n_std}, 4 символа), паттерн 50", dna_text, dna_pat))

    worst_text = "a" * n_worst + "b"
    worst_pat = "a" * min(500, n_worst // 2) + "b"
    datasets.append((f"Худший случай ('a'*{n_worst} + 'b')", worst_text, worst_pat))

    anagram_text = "abcd" * n_col
    anagram_pat = "dcba" * 10
    datasets.append((f"Коллизии хеша ({n_col * 4}), паттерн 40", anagram_text, anagram_pat))

    return datasets


def measure_time(func, text, pattern, runs=5):
    """Возвращает медианное время выполнения в миллисекундах"""
    func(text, pattern)  #Прогрев
    times = []
    for _ in range(runs):
        gc.collect()
        start = time.perf_counter()
        func(text, pattern)
        end = time.perf_counter()
        times.append((end - start) * 1000)
    return statistics.median(times)


def measure_memory(func, text, pattern):
    """Возвращает пиковое потребление памяти в килобайтах"""
    gc.collect()
    tracemalloc.start()
    func(text, pattern)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024


def run_all_benchmarks(scale=1.0, runs=5):
    """Запускает замеры по всем наборам и возвращает список результатов"""
    datasets = generate_datasets(scale=scale)
    report = []

    for test_name, text, pattern in datasets:
        expected = brute_force(text, pattern)
        rows = []
        for display_name, func in ALGORITHMS.values():
            actual = func(text, pattern)
            if actual != expected:
                raise RuntimeError(f"Ошибка корректности в '{display_name}' на '{test_name}'")
            elapsed_ms = measure_time(func, text, pattern, runs=runs)
            peak_kb = measure_memory(func, text, pattern)
            rows.append((display_name, elapsed_ms, peak_kb))
        report.append((test_name, rows))

    return report
