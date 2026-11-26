"""核对基准或变式运行生成的 CSV。"""
import argparse
import csv
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--variant', action='store_true')
    args = parser.parse_args()
    if args.variant:
        name = 'variant_summary.csv'
        fields = ('order_count', 'total_amount_cent')
        expected = {'book': (2, 5700), 'pen': (1, 1750), 'tool': (2, 3000)}
    else:
        name = 'category_summary.csv'
        fields = ('total_amount_cent',)
        expected = {'book': (4990,), 'pen': (2000,), 'food': (500,)}
    path = Path(__file__).resolve().parent / 'results' / name
    if not path.is_file():
        parser.exit(1, f'未找到 {path}。请先运行对应模式。\n')
    try:
        with path.open(encoding='utf-8-sig', newline='') as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != ['category', *fields]:
                raise ValueError('CSV 表头与当前模式不符')
            actual = {}
            for row in reader:
                category = row['category']
                if category in actual:
                    raise ValueError(f'重复的类别行 {category}')
                actual[category] = tuple(int(row[field]) for field in fields)
        differences = [key for key in sorted(actual.keys() | expected.keys()) if actual.get(key) != expected.get(key)]
        if differences:
            raise ValueError(f'请核对这些类别的笔数或金额（以表头为准）：{", ".join(differences)}')
    except (ValueError, TypeError) as error:
        parser.exit(1, f'输出核对失败：{error}\n')
    print('输出核对通过', name, '类别数', len(actual), '合计金额（分）', sum(values[-1] for values in actual.values()))


if __name__ == '__main__':
    main()
