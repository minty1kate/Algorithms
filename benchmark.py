import gc
import math
import random
import string
import time
import tracemalloc
import matplotlib.pyplot as plt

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

T_STUDENT_N6 = 2.5706


def generate_datasets(scale=1.0):
    """Генерирует 3 класса данных (лучший, случайный, худший) для разных размеров"""
    random.seed(42)
    sizes = [int(10000 * scale), int(25000 * scale), int(50000 * scale)]
    datasets = []

    for n in sizes:
        m = max(10, int(100 * scale))
        best_text = "a" * n
        best_pat = "b" * m
        datasets.append(("Лучший случай", n, best_text, best_pat))

        rand_text = "".join(random.choices(string.ascii_lowercase, k=n))
        rand_pat = rand_text[n // 2 : n // 2 + m]
        datasets.append(("Случайный текст", n, rand_text, rand_pat))

        worst_text = "a" * n + "b"
        worst_pat = "a" * m + "b"
        datasets.append(("Худший случай", n, worst_text, worst_pat))

    return datasets


def measure_time_stats(func, text, pattern, runs=6):
    """Считает среднее время и доверительный интервал (мс) по N запускам"""
    func(text, pattern)  #Прогрев кэша
    times = []
    for _ in range(runs):
        gc.collect()
        start = time.perf_counter()
        func(text, pattern)
        end = time.perf_counter()
        times.append((end - start) * 1000)

    n_runs = len(times)
    mean_t = sum(times) / n_runs
    if n_runs > 1:
        variance = sum((t - mean_t) ** 2 for t in times) / (n_runs - 1)
        std_dev = math.sqrt(variance)
        t_coeff = T_STUDENT_N6 if n_runs == 6 else 2.0
        delta = t_coeff * (std_dev / math.sqrt(n_runs))
    else:
        delta = 0.0

    return mean_t, delta


def measure_memory(func, text, pattern):
    """Возвращает пиковое потребление памяти в КБ"""
    gc.collect()
    tracemalloc.start()
    func(text, pattern)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024


def plot_results(report, filename="charts.png"):
    """Строит графики по классам данных: только точки и доверительные интервалы"""
    classes = ["Лучший случай", "Случайный текст", "Худший случай"]
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    for ax, cls_name in zip(axes, classes):
        cls_records = [r for r in report if r[0] == cls_name]
        for display_name, _ in ALGORITHMS.values():
            xs, ys, errs = [], [], []
            for _, size, rows in cls_records:
                for name, mean_t, delta, _ in rows:
                    if name == display_name:
                        xs.append(size)
                        ys.append(mean_t)
                        errs.append(delta)
            ax.errorbar(xs, ys, yerr=errs, fmt="o", capsize=4, label=display_name)

        ax.set_title(cls_name)
        ax.set_xlabel("Размер текста (n)")
        ax.set_ylabel("Время работы (мс)")
        ax.grid(True, linestyle="--", alpha=0.5)

    axes[-1].legend(bbox_to_anchor=(1.05, 1), loc="upper left", fontsize=8)
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()


def run_all_benchmarks(scale=1.0, runs=6, save_plot=True):
    """Запускает замеры по всем классам и размерам"""
    datasets = generate_datasets(scale=scale)
    report = []

    for cls_name, size, text, pattern in datasets:
        expected = brute_force(text, pattern)
        rows = []
        for display_name, func in ALGORITHMS.values():
            actual = func(text, pattern)
            if actual != expected:
                raise RuntimeError(f"Ошибка корректности в '{display_name}'")
            mean_t, delta = measure_time_stats(func, text, pattern, runs=runs)
            peak_kb = measure_memory(func, text, pattern)
            rows.append((display_name, mean_t, delta, peak_kb))
        report.append((cls_name, size, rows))

    if save_plot:
        plot_results(report)
    return report
