import argparse
import os
import sys

from benchmark import ALGORITHMS, run_all_benchmarks


def build_parser():
    """Создает парсер аргументов командной строки"""
    parser = argparse.ArgumentParser(
        description="Утилита для поиска подстроки и сравнения производительности алгоритмов",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Выводить полный Traceback при возникновении ошибок",
    )

    subparsers = parser.add_subparsers(dest="command", help="Доступные режимы работы")

    bench_parser = subparsers.add_parser(
        "benchmark", help="Запустить пакетное тестирование времени и памяти"
    )
    bench_parser.add_argument(
        "--scale",
        type=float,
        default=1.0,
        help="Масштаб длины тестовых строк (по умолчанию 1.0)",
    )
    bench_parser.add_argument(
        "--runs",
        type=int,
        default=6,
        help="Количество прогонов для расчета среднего и доверительного интервала (по умолчанию 6)",
    )
    bench_parser.add_argument(
        "--output",
        type=str,
        default="",
        help="Путь к файлу для сохранения результатов",
    )

    search_parser = subparsers.add_parser(
        "search", help="Найти вхождения подстроки выбранным алгоритмом"
    )
    search_parser.add_argument(
        "--algo",
        type=str,
        default="kmp",
        choices=list(ALGORITHMS.keys()),
        help="Алгоритм поиска (по умолчанию kmp)",
    )
    source_group = search_parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument("--text", type=str, help="Исходный текст строкой")
    source_group.add_argument("--file", type=str, help="Путь к текстовому файлу")
    search_parser.add_argument("--pattern", type=str, required=True, help="Искомая подстрока")

    return parser


def format_benchmark_report(report):
    """Форматирует результаты бенчмарка в читаемый текст"""
    lines = []
    for cls_name, size, rows in report:
        lines.append(f"=== {cls_name} (размер n = {size}) ===")
        lines.append(f"{'Алгоритм':<24} | {'Время +- delta (мс)':>22} | {'Память (КБ)':>12}")
        lines.append("-" * 64)
        for name, mean_t, delta, peak_kb in rows:
            time_str = f"{mean_t:.3f} +- {delta:.3f}"
            lines.append(f"{name:<24} | {time_str:>22} | {peak_kb:>12.2f}")
        lines.append("")
    return "\n".join(lines)


def handle_benchmark(args):
    if args.scale <= 0:
        raise ValueError("Параметр --scale должен быть положительным числом")
    if args.runs < 1:
        raise ValueError("Параметр --runs должен быть не меньше 1")

    report = run_all_benchmarks(scale=args.scale, runs=args.runs)
    output_text = format_benchmark_report(report)
    print(output_text)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output_text)
        print(f"Результаты сохранены в файл: {args.output}")
        print("Графики сохранены в файл: charts.png")


def handle_search(args):
    if args.file:
        if not os.path.isfile(args.file):
            raise FileNotFoundError(f"Файл не найден: {args.file}")
        with open(args.file, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        text = args.text

    display_name, func = ALGORITHMS[args.algo]
    positions = func(text, args.pattern)
    print(f"Алгоритм: {display_name}")
    print(f"Найдено вхождений: {len(positions)}")
    print(f"Индексы: {positions}")


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    try:
        if args.command == "benchmark":
            handle_benchmark(args)
        elif args.command == "search":
            handle_search(args)
        return 0
    except Exception as err:
        if args.debug:
            raise
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
