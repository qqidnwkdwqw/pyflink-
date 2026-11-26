"""课前实际最小作业验收；不依赖其他讲模块。"""
def main():
    from pyflink.common import Types
    from pyflink.datastream import StreamExecutionEnvironment
    env=StreamExecutionEnvironment.get_execution_environment();env.set_parallelism(1)
    env.from_collection([1,2,3],type_info=Types.INT()).map(lambda x:x*10,output_type=Types.INT()).print('SMOKE')
    env.execute('lab-environment-smoke')
if __name__=='__main__':main()
