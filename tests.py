import pytest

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
from benchmark import run_all_benchmarks

ALL_ALGOS = [
    brute_force,
    knuth_morris_pratt,
    rabin_karp_poly,
    rabin_karp_sum,
    aho_corasick,
    boyer_moore_horspool,
    z_function,
    suffix_array_search,
]

TEST_CASES = [
    ("abracadabra", "abra", [0, 7]),
    ("hello world", "world", [6]),
    ("алгоритмы поиска подстроки", "поиск", [10]),
    ("aaaaa", "aaa", [0, 1, 2]),
    ("abababa", "aba", [0, 2, 4]),
    ("abcdefg", "xyz", []),
    ("aaaaab", "aaaac", []),
    ("abc", "", []),
    ("", "abc", []),
    ("", "", []),
    ("abc", "abcdef", []),
    ("exact", "exact", [0]),
    ("a\0", "a", [0]),
    ("a\0b\0a", "a\0b", [0]),
]


@pytest.mark.parametrize("func", ALL_ALGOS)
@pytest.mark.parametrize("text, pattern, expected", TEST_CASES)
def test_substring_search(func, text, pattern, expected):
    """Проверяет корректность поиска для всех алгоритмов и тестовых случаев"""
    assert func(text, pattern) == expected


def test_benchmark_runner():
    """Проверяет работу модуля замеров на уменьшенном масштабе"""
    report = run_all_benchmarks(scale=0.01, runs=2, save_plot=False)
    assert len(report) == 9
    for _, _, rows in report:
        assert len(rows) == len(ALL_ALGOS)
