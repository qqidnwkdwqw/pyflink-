"""补两个配置后，一次运行有状态去重和SQL窗口两个有限阶段。"""
from case_core import ROOT,load_users,write_jsonl,write_csv
from pipeline_core import run_stage
from window_sql import execute_windows

KEY_FIELD='TODO'  # TODO 1：业务订单标识，不是用户标识
WINDOW_SECONDS=None  # TODO 2：本实验窗口长度

def main():
    if KEY_FIELD not in ('order_id','user_id') or not isinstance(WINDOW_SECONDS,int):raise ValueError('先补KEY_FIELD与WINDOW_SECONDS')
    texts=[s for s in (ROOT/'data/replayed.jsonl').read_text('utf-8').splitlines() if s.strip()]
    events=run_stage(texts,load_users(ROOT/'data/users.csv'),False,KEY_FIELD)
    accepted=[x['order'] for x in events if x['tag']=='KEEP'];write_jsonl(ROOT/'results/accepted.jsonl',accepted)
    write_jsonl(ROOT/'results/routes.jsonl',events)
    values=execute_windows(accepted,WINDOW_SECONDS);write_csv(ROOT/'results/window_summary.csv',values)
    print('KEEP',len(accepted),'业务金额',sum(x['amount'] for x in accepted));print(values)
if __name__=='__main__':main()
