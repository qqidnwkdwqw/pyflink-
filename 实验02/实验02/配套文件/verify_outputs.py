"""只读核对分类文件、CSV与SQLite；不启动Flink。"""
from pathlib import Path
import csv,json,sqlite3
ROOT=Path(__file__).resolve().parent
def lines(name):return [json.loads(s) for s in (ROOT/'results'/name).read_text('utf-8').splitlines() if s.strip()]
clean=lines('clean.jsonl');dirty=lines('dirty.jsonl')
assert len(clean)==4 and len(dirty)==2
assert {r['order_id'] for r in clean}=={'o9001','o9002','o9003','o9004'}
assert sum(r['amount'] for r in clean)==7490
assert all(x['tag']=='DIRTY' and x.get('reason') for x in dirty)
with (ROOT/'results/user_stats.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
actual={r['user_id']:(int(r['order_count']),int(r['total_amount_cent'])) for r in rows}
expected={'u1':(2,4990),'u2':(1,2000),'u3':(1,500)}
assert len(rows)==3 and actual==expected,(actual,expected)
path=(ROOT/'results/serving.db').resolve();assert path.is_file()
with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as db:stored={r[0]:(r[1],r[2]) for r in db.execute('SELECT * FROM user_stats')}
assert stored==expected,stored
print('分类和数据库输出核对通过：4合格2异常，3用户4笔7490分；框架执行按真实日志确认')
