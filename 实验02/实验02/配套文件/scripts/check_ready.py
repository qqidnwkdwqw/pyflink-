"""只读报告，不安装，不替代Flink实际运行。"""
import sys,os,shutil
from importlib.metadata import version,PackageNotFoundError
print('Python',sys.version.split()[0],sys.executable)
print('JAVA_HOME',os.environ.get('JAVA_HOME'),'java',shutil.which('java'))
try:print('PyFlink',version('apache-flink'))
except PackageNotFoundError:print('未安装课程PyFlink，请在实验前完成环境验收')
