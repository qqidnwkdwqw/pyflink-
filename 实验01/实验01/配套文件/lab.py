"""实验1：基准订单累计与独立转换链。"""
import argparse
import csv  

from case_core import ROOT, write_csv


def valid(row):
    # row = (order_id, category, quantity, unit_price_cent, status)
    return row[4] == 'PAID' and row[2] > 0 and row[3] > 0


def amount(row):
    return row[2] * row[3]


def build_variant(source):
    """返回含类别、累计笔数、累计金额（分）的 DataStream。"""
    from pyflink.common import Types

    summary_type = Types.TUPLE([Types.STRING(), Types.LONG(), Types.LONG()])
    return (
        source.filter(valid)
        .map(lambda row: (row[1], 1, amount(row)), output_type=summary_type)
        .key_by(lambda row: row[0])
        .reduce(lambda a, b: (a[0], a[1] + b[1], a[2] + b[2]))
    )


def main():
    from pyflink.common import Types
    from pyflink.datastream import RuntimeExecutionMode, StreamExecutionEnvironment

    parser = argparse.ArgumentParser()
    parser.add_argument('--variant', action='store_true', help='运行新数据的转换链')
    args = parser.parse_args()
    input_name = 'orders_variant.csv' if args.variant else 'orders.csv'
    with (ROOT / 'data' / input_name).open(encoding='utf-8-sig', newline='') as file:
        data = [
            (r['order_id'], r['category'], int(r['quantity']), int(r['unit_price_cent']), r['status'])
            for r in csv.DictReader(file)
        ]
    if valid(data[0]) is NotImplemented or amount(data[0]) is NotImplemented:
        raise ValueError('请先补齐 valid 和 amount')

    env = StreamExecutionEnvironment.get_execution_environment()
    env.set_parallelism(1)
    env.set_runtime_mode(RuntimeExecutionMode.STREAMING)
    env.add_python_file(str(ROOT / 'lab.py'))
    env.add_python_file(str(ROOT / 'case_core.py'))
    order_type = Types.TUPLE([Types.STRING(), Types.STRING(), Types.INT(), Types.INT(), Types.STRING()])
    source = env.from_collection(data, type_info=order_type)

    if args.variant:
        result = build_variant(source)
        output_name = 'variant_summary.csv'
        columns = ('category', 'order_count', 'total_amount_cent')
    else:
        result = (
            source.filter(valid)
            .map(lambda row: (row[1], amount(row)), output_type=Types.TUPLE([Types.STRING(), Types.LONG()]))
            .key_by(lambda row: row[0])
            .reduce(lambda a, b: (a[0], a[1] + b[1]))
        )
        output_name = 'category_summary.csv'
        columns = ('category', 'total_amount_cent')

    latest = {}
    with result.execute_and_collect() as output:
        for row in output:
            latest[row[0]] = row
            print('TOTAL', *row)
    rows = [dict(zip(columns, latest[category], strict=True)) for category in sorted(latest)]
    output_path = write_csv(ROOT / 'results' / output_name, rows, columns)
    print('结果文件', output_path)


if __name__ == '__main__':
    main()
