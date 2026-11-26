"""本讲分流和去重；reference为纯规则核对，默认才使用PyFlink。"""
import json
from collections import defaultdict
from case_core import ROOT,parse_order

def payload(r):return json.dumps([r['user_id'],r['amount'],r['event_time']],ensure_ascii=False,separators=(',',':'))

def reference_stage(texts,users,key_field='order_id'):
    state={};out=[]
    for text in texts:
        try:r=parse_order(text)
        except (ValueError,TypeError,KeyError) as e:
            out.append(dict(tag='DIRTY',raw=text,reason=str(e)));continue
        key=r[key_field];current=payload(r);previous=state.get(key)
        if previous is None:state[key]=current;tag='KEEP'
        else:tag='DUPLICATE' if previous==current else 'CONFLICT'
        out.append(dict(tag=tag,order=dict(r,region=users.get(r['user_id'],'未知地区'))))
    return out

def run_stage(texts,users,reference=False,key_field='order_id'):
    if reference:return reference_stage(texts,users,key_field)
    from pyflink.common import Types
    from pyflink.datastream import StreamExecutionEnvironment,RuntimeExecutionMode
    from pyflink.datastream.functions import ProcessFunction,KeyedProcessFunction
    from pyflink.datastream.state import ValueStateDescriptor
    class Parse(ProcessFunction):
        def process_element(self,text,ctx):
            try:r=parse_order(text)
            except (ValueError,TypeError,KeyError) as e:
                yield json.dumps(dict(tag='DIRTY',raw=text,reason=str(e)),ensure_ascii=False);return
            yield json.dumps(dict(tag='CLEAN',order=r),ensure_ascii=False)
    class FirstOrder(KeyedProcessFunction):
        def open(self,ctx):self.first=ctx.get_state(ValueStateDescriptor('first-order-content-v1',Types.STRING()))
        def process_element(self,text,ctx):
            value=json.loads(text)
            if value['tag']=='DIRTY':yield text;return
            r=value['order'];current=payload(r);old=self.first.value()
            if old is None:self.first.update(current);tag='KEEP'
            else:tag='DUPLICATE' if old==current else 'CONFLICT'
            yield json.dumps(dict(tag=tag,order=dict(r,region=users.get(r['user_id'],'未知地区'))),ensure_ascii=False)
    def route(text):
        value=json.loads(text)
        return value['order'][key_field] if value['tag']=='CLEAN' else '_invalid_'
    env=StreamExecutionEnvironment.get_execution_environment();env.set_parallelism(1);env.set_runtime_mode(RuntimeExecutionMode.STREAMING)
    for name in ['case_core.py','pipeline_core.py']:env.add_python_file(str(ROOT/name))
    source=env.from_collection(texts,type_info=Types.STRING())
    events=(source.process(Parse(),output_type=Types.STRING()).key_by(route,key_type=Types.STRING())
      .process(FirstOrder(),output_type=Types.STRING()).uid('course-order-first-v1'))
    with events.execute_and_collect() as stream:return [json.loads(text) for text in stream]
