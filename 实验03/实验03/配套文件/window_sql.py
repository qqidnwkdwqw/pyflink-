"""本讲SQL事件时间运行模块。--reference仅手算分桶，不执行Flink。"""
import argparse,json
from pathlib import Path
from datetime import datetime
from case_core import ROOT,load_orders,reference_windows,write_csv

def make_table(rows,seconds=5):
    from pyflink.common import Row,Types
    from pyflink.datastream import StreamExecutionEnvironment,RuntimeExecutionMode
    from pyflink.table import StreamTableEnvironment,EnvironmentSettings,Schema,DataTypes
    env=StreamExecutionEnvironment.get_execution_environment();env.set_parallelism(1)
    env.set_runtime_mode(RuntimeExecutionMode.STREAMING)
    names=['order_id','user_id','amount','region','ts_ms']
    types=[Types.STRING(),Types.STRING(),Types.LONG(),Types.STRING(),Types.LONG()]
    data=[Row(r['order_id'],r['user_id'],r['amount'],r['region'],int(datetime.fromisoformat(r['event_time']).timestamp()*1000)) for r in rows]
    stream=env.from_collection(data,type_info=Types.ROW_NAMED(names,types))
    t_env=StreamTableEnvironment.create(env,EnvironmentSettings.in_streaming_mode())
    t_env.get_config().set_local_timezone('UTC')
    schema=(Schema.new_builder().column('order_id',DataTypes.STRING())
       .column('user_id',DataTypes.STRING()).column('amount',DataTypes.BIGINT())
       .column('region',DataTypes.STRING()).column('ts_ms',DataTypes.BIGINT())
       .column_by_expression('event_ts','TO_TIMESTAMP_LTZ(ts_ms, 3)')
       .watermark('event_ts',f"event_ts - INTERVAL '{seconds}' SECOND").build())
    table=t_env.from_data_stream(stream,schema);t_env.create_temporary_view('accepted_orders',table)
    return t_env

def window_sql(seconds=10):
    if not isinstance(seconds,int) or seconds<=0:raise ValueError('窗口长度必须为正整数')
    return f"""SELECT window_start,window_end,region,COUNT(*) AS order_count,
    SUM(amount) AS total_amount_cent FROM TABLE(TUMBLE(TABLE accepted_orders,
    DESCRIPTOR(event_ts),INTERVAL '{seconds}' SECOND))
    GROUP BY window_start,window_end,region"""

def execute_windows(rows,seconds=10,query=None):
    t_env=make_table(rows);result=t_env.sql_query(query or window_sql(seconds))
    names=result.get_resolved_schema().get_column_names();out=[]
    with result.execute().collect() as iterator:
        for row in iterator:
            value={k:(v.isoformat() if hasattr(v,'isoformat') else v) for k,v in zip(names,row)}
            for key in ('window_start','window_end'):
                if key in value and not value[key].endswith(('+00:00','Z')):value[key]+='+00:00'
            out.append(value)
    return sorted(out,key=lambda r:(r['window_start'],r.get('rank_no',0),r['region']))

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=ROOT/'data/orders_window.jsonl')
    p.add_argument('--seconds',type=int,default=10);p.add_argument('--reference',action='store_true')
    p.add_argument('--output',type=Path,default=ROOT/'results/window_summary.csv');a=p.parse_args()
    rows=load_orders(a.input)
    out=reference_windows(rows,a.seconds) if a.reference else execute_windows(rows,a.seconds)
    print('参考分桶，未启动Flink' if a.reference else 'PyFlink实际SQL结果，UTC')
    print(json.dumps(out,ensure_ascii=False,indent=2));write_csv(a.output,out)
if __name__=='__main__':main()
