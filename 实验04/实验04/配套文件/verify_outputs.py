"""只读核对完整与公开文件的一致范围。"""
from pathlib import Path
import argparse,csv
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();target=a.output.resolve()
def read(name):
 with (target/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
full=read('internal/region_summary.csv');public=read('public/region_summary.csv');windows=read('public/window_summary.csv')
assert len(full)==3 and sum(int(r['total_amount_cent']) for r in full)==7490
assert len(public)==1 and public[0]['region']=='华北' and int(public[0]['order_count'])==2 and int(public[0]['total_amount_cent'])==4990
assert set(public[0])=={'region','order_count','total_amount_cent'}
assert len(windows)==1 and sum(int(r['total_amount_cent']) for r in windows)==4990
page=(target/'public/report.html').read_text('utf-8')
assert '完整金额7490分' in page and '本页展示4990分' in page and '未展示2500分' in page
assert 'user_id' not in page and 'order_id' not in page
assert {p.name for p in (target/'public').iterdir()}=={'report.html','region_summary.csv','window_summary.csv'}
print('公开两图范围与文件核对通过：内部7490，展示4990，未展示2500；只发布public')
