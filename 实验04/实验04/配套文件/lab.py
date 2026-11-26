"""只补发布阈值与输出目录；程序已提供两幅可核对图表。"""
import re
from case_core import ROOT,load_orders
from make_report import create_report

MIN_COUNT=None  # TODO 1：公开地区至少包含2笔订单
OUTPUT_NAME=None  # TODO 2：为本次结果选一个新目录名，例如public-r01

def main():
    if MIN_COUNT!=2 or not isinstance(OUTPUT_NAME,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}',OUTPUT_NAME):raise ValueError('按任务补阈值和单层结果目录名')
    target=ROOT/'results'/OUTPUT_NAME
    if target.exists():raise FileExistsError('已有结果，请换一个新目录名，避免覆盖')
    create_report(load_orders(ROOT/'data/orders_window.jsonl'),target,MIN_COUNT)
if __name__=='__main__':main()
