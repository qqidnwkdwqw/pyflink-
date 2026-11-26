"""只读检查，不安装、不修改系统。"""
import sys,os,platform,shutil,subprocess,json,sqlite3
from pathlib import Path
from importlib.metadata import version,PackageNotFoundError

def command(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=20)
        return {'returncode':p.returncode,'output':(p.stdout+p.stderr).strip()}
    except Exception as exc:return {'error':str(exc)}

def main():
    try:flink=version('apache-flink')
    except PackageNotFoundError:flink='未安装'
    report={'platform':platform.platform(),'machine':platform.machine(),
      'python':sys.version,'executable':sys.executable,
      'in_venv':sys.prefix!=sys.base_prefix,'java_path':shutil.which('java'),
      'JAVA_HOME':os.environ.get('JAVA_HOME'),'java':command(['java','-version']),
      'pyflink':flink,'sqlite_python':sqlite3.sqlite_version,
      'cwd':str(Path.cwd()),'pip_check':command([sys.executable,'-m','pip','check'])}
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if platform.system()!='Linux':print('课程目标是WSL Linux；请不要在Windows解释器安装后当成WSL环境。')
    if not report['in_venv']:print('请先激活课程虚拟环境。')
if __name__=='__main__':main()
