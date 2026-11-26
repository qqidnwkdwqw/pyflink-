"""本讲业务报表：标准库生成离线HTML，图表值直接来自聚合CSV。"""
import argparse,csv,html,json
from pathlib import Path
from case_core import ROOT,load_orders,regions,reference_windows,write_csv

def bars(values,label_key,value_key,title):
    maximum=max([r[value_key] for r in values]+[1]);parts=['<h2>'+html.escape(title)+'</h2>']
    for r in values:
        label=html.escape(str(r[label_key]));value=r[value_key]
        parts.append(f'<div class="row"><span>{label}</span><div class="track"><div class="bar" style="width:{value/maximum*100:.3f}%"></div></div><strong>{value/100:.2f}元</strong></div>')
    return ''.join(parts)

def create_report(rows,output,min_count=1):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    full=regions(rows);visible=[r for r in full if r['order_count']>=min_count]
    windows=reference_windows(rows);times={}
    for r in windows:times[r['window_start']]=times.get(r['window_start'],0)+r['total_amount_cent']
    timeline=[dict(window_start=k,total_amount_cent=v) for k,v in sorted(times.items())]
    write_csv(output/'internal/region_summary.csv',full);write_csv(output/'internal/window_summary.csv',windows)
    # If disclosure suppresses groups, the time chart must use the same accepted region set.
    allowed={r['region'] for r in visible};display_times={}
    for r in windows:
        if r['region'] in allowed:display_times[r['window_start']]=display_times.get(r['window_start'],0)+r['total_amount_cent']
    display=[dict(window_start=k,total_amount_cent=v) for k,v in sorted(display_times.items())]
    public=output/'public';public.mkdir(exist_ok=True)
    write_csv(public/'region_summary.csv',visible,['region','order_count','total_amount_cent'])
    write_csv(public/'window_summary.csv',display,['window_start','total_amount_cent'])
    total=sum(r['amount'] for r in rows);shown=sum(r['total_amount_cent'] for r in visible)
    text=f'虚构订单 {len(rows)}笔；完整金额{total}分；本页展示{shown}分；未展示{total-shown}分。按地区订单数阈值{min_count}展示，UTC，金额图用元。'
    page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>订单分析报告</title><style>body{font:18px/1.8 Microsoft YaHei,sans-serif;max-width:1050px;margin:30px auto;padding:0 20px;color:#243548}h1{color:#173f7a}.row{display:flex;align-items:center;gap:14px;margin:16px 0}.row span{width:280px;word-break:break-all}.track{flex:1;background:#eef2f6;height:26px}.bar{background:#00a0ea;height:26px}strong{width:120px}p{padding:12px 0}</style><h1>订单分析报告</h1><p>'+html.escape(text)+'</p>'
    page+=bars(visible,'region','total_amount_cent','各地区总销售额')+bars(display,'window_start','total_amount_cent','各10秒窗口展示金额')
    page+='<p>结论仅适用于给定虚构样本，不推断长期趋势。未知地区保留在完整统计中；阈值与聚合不自动消除隐私风险。</p></html>'
    (public/'report.html').write_text(page,'utf-8');print(text);print((public/'report.html').resolve())
    return full,windows

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=ROOT/'data/orders_window.jsonl');p.add_argument('--output',type=Path,default=ROOT/'results');p.add_argument('--min-count',type=int,default=1);a=p.parse_args()
    if a.min_count<1:p.error('min-count至少1')
    create_report(load_orders(a.input),a.output,a.min_count)
if __name__=='__main__':main()
