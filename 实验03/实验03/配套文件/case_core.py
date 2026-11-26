"""本讲独立的数据接口、参考计算与文件读写。不跨讲导入。"""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import json,csv
ROOT=Path(__file__).resolve().parent

def parse_order(text):
    value=json.loads(text)
    fields=('order_id','user_id','amount','event_time')
    if not isinstance(value,dict) or any(k not in value for k in fields):raise ValueError('订单缺少必需字段')
    if any(not isinstance(value[k],str) or not value[k].strip() for k in ('order_id','user_id','event_time')):raise ValueError('编号和时间须为非空字符串')
    if type(value['amount'])is not int or not 0<value['amount']<=9223372036854775807:raise ValueError('amount须为BIGINT范围内的正整数分')
    when=datetime.fromisoformat(value['event_time'].replace('Z','+00:00'))
    if when.tzinfo is None:raise ValueError('event_time须带时区')
    row={k:value[k] for k in fields};row['order_id']=row['order_id'].strip();row['user_id']=row['user_id'].strip()
    row['event_time']=when.astimezone(timezone.utc).isoformat()
    if 'region' in value:row['region']=value['region']
    return row

def load_orders(path):return [parse_order(s) for s in Path(path).read_text('utf-8-sig').splitlines() if s.strip()]
def load_users(path):
    out={}
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            uid=row['user_id'].strip();region=row['region'].strip()
            if not uid or not region or uid in out:raise ValueError('资料键为空或重复：'+uid)
            out[uid]=region
    return out

def enrich(rows,users):return [dict(r,region=users.get(r['user_id'],'未知地区')) for r in rows]
def reference_windows(rows,seconds=10):
    if seconds<=0:raise ValueError('窗口长度必须为正')
    totals=defaultdict(lambda:[0,0])
    for r in rows:
        ms=int(datetime.fromisoformat(r['event_time']).timestamp()*1000)
        start=ms//(seconds*1000)*(seconds*1000)
        totals[(start,r['region'])][0]+=1;totals[(start,r['region'])][1]+=r['amount']
    return [dict(window_start=datetime.fromtimestamp(k[0]/1000,timezone.utc).isoformat(),window_end=datetime.fromtimestamp(k[0]/1000+seconds,timezone.utc).isoformat(),region=k[1],order_count=v[0],total_amount_cent=v[1]) for k,v in sorted(totals.items())]

def regions(rows):
    values=defaultdict(lambda:[0,0])
    for r in rows:values[r['region']][0]+=1;values[r['region']][1]+=r['amount']
    return [dict(region=k,order_count=v[0],total_amount_cent=v[1]) for k,v in sorted(values.items())]

def write_csv(path,rows,columns=None):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if not rows and not columns:raise ValueError('空结果需要列名')
    columns=columns or list(rows[0])
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(rows)
    return path
def write_jsonl(path,rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='\n') as f:
        for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
