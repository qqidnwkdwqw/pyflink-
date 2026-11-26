"""核对去重与SQL窗口输出，不能替代真实Flink运行。"""
from pathlib import Path
from collections import Counter
from datetime import datetime
import json,csv
ROOT=Path(__file__).resolve().parent
events=[json.loads(s) for s in (ROOT/'results/routes.jsonl').read_text('utf-8').splitlines() if s.strip()]
assert Counter(x['tag'] for x in events)=={'KEEP':4,'DUPLICATE':2}
accepted=[json.loads(s) for s in (ROOT/'results/accepted.jsonl').read_text('utf-8').splitlines() if s.strip()]
assert len(accepted)==4 and len({r['order_id'] for r in accepted})==4 and sum(r['amount'] for r in accepted)==7490
with (ROOT/'results/window_summary.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
def sec(s):return datetime.fromisoformat(s.replace('Z','+00:00')).second
actual={(sec(r['window_start']),sec(r['window_end']),r['region']):(int(r['order_count']),int(r['total_amount_cent'])) for r in rows}
expected={(0,10,'华北'):(2,4990),(0,10,'华东'):(1,2000),(10,20,'未知地区'):(1,500)}
assert len(rows)==3 and actual==expected,(actual,expected)
print('输出核对通过：KEEP4/7490，DUPLICATE2/4990，窗口6990与500；实际运行证据单独保留')
