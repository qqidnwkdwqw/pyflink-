"""只补金额条件与UPSERT的赋值部分。"""
import json,sqlite3
from case_core import ROOT,write_csv,write_jsonl

def valid_amount(value):
    return type(value) is int and 1 <= value <= 100_000_000

UPDATE_ASSIGNMENT = (
    'order_count = excluded.order_count, '
    'total_amount_cent = excluded.total_amount_cent'
)

def main():
    if valid_amount(1) is NotImplemented or UPDATE_ASSIGNMENT is None:raise ValueError('先补lab.py的两处TODO')
    from pyflink.common import Types
    from pyflink.datastream import StreamExecutionEnvironment,RuntimeExecutionMode
    from pyflink.datastream.functions import ProcessFunction
    from pyflink.table import TableEnvironment,EnvironmentSettings,DataTypes
    class Clean(ProcessFunction):
        def process_element(self,text,ctx):
            try:
                r=json.loads(text)
                if not isinstance(r,dict) or any(k not in r for k in ('order_id','user_id','amount','event_time')):raise ValueError('MISSING_FIELD')
                if not valid_amount(r['amount']):raise ValueError('AMOUNT_RULE')
                if any(not isinstance(r[k],str) for k in ('order_id','user_id','event_time')):raise ValueError('FIELD_TYPE')
                r['order_id']=r['order_id'].strip();r['user_id']=r['user_id'].strip()
                if not r['order_id'] or not r['user_id']:raise ValueError('EMPTY_ID')
                from datetime import datetime,timezone
                when=datetime.fromisoformat(r['event_time'].replace('Z','+00:00'))
                if when.tzinfo is None:raise ValueError('TIME_ZONE')
                r['event_time']=when.astimezone(timezone.utc).isoformat()
                yield json.dumps(dict(tag='CLEAN',order=r),ensure_ascii=False)
            except (ValueError,TypeError,KeyError) as e:yield json.dumps(dict(tag='DIRTY',raw=text,reason=str(e)),ensure_ascii=False)
    texts=[s for s in (ROOT/'data/raw_orders.jsonl').read_text('utf-8').splitlines() if s.strip()]
    env=StreamExecutionEnvironment.get_execution_environment();env.set_runtime_mode(RuntimeExecutionMode.STREAMING);env.set_parallelism(1);env.add_python_file(str(ROOT/'lab.py'));env.add_python_file(str(ROOT/'case_core.py'))
    events=env.from_collection(texts,type_info=Types.STRING()).process(Clean(),output_type=Types.STRING())
    with events.execute_and_collect() as iterator:values=[json.loads(s) for s in iterator]
    clean=[v['order'] for v in values if v['tag']=='CLEAN'];dirty=[v for v in values if v['tag']=='DIRTY']
    write_jsonl(ROOT/'results/clean.jsonl',clean);write_jsonl(ROOT/'results/dirty.jsonl',dirty)
    t=TableEnvironment.create(EnvironmentSettings.in_batch_mode())
    schema=DataTypes.ROW([DataTypes.FIELD('order_id',DataTypes.STRING()),DataTypes.FIELD('user_id',DataTypes.STRING()),DataTypes.FIELD('amount',DataTypes.BIGINT())])
    t.create_temporary_view('clean_orders',t.from_elements([(r['order_id'],r['user_id'],r['amount']) for r in clean],schema))
    query=t.sql_query('SELECT user_id,COUNT(*) AS order_count,SUM(amount) AS total_amount_cent FROM clean_orders GROUP BY user_id')
    with query.execute().collect() as output:summary=[dict(user_id=r[0],order_count=r[1],total_amount_cent=r[2]) for r in output]
    sql='INSERT INTO user_stats VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET '+UPDATE_ASSIGNMENT
    with sqlite3.connect(ROOT/'results/serving.db') as db:
        db.execute('CREATE TABLE IF NOT EXISTS user_stats(user_id TEXT PRIMARY KEY,order_count INTEGER,total_amount_cent INTEGER)')
        # Identical snapshots are written twice on purpose; correct UPSERT must not double the values.
        for _ in range(2):
            for r in summary:db.execute(sql,(r['user_id'],r['order_count'],r['total_amount_cent']))
        final=[dict(user_id=r[0],order_count=r[1],total_amount_cent=r[2]) for r in db.execute('SELECT * FROM user_stats ORDER BY user_id')]
    write_csv(ROOT/'results/user_stats.csv',final);print('CLEAN',len(clean),'DIRTY',len(dirty));print(final)
if __name__=='__main__':main()
