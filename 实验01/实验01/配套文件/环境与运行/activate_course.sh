#!/usr/bin/env bash
# 必须使用source调用，只修改当前shell的JAVA_HOME/PATH与venv。
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  echo "用法：source lab01/环境与运行/activate_course.sh course"
  exit 2
fi
course_root="${COURSE_ROOT:-$HOME/course-flink}"
if ! command -v javac >/dev/null 2>&1; then
  echo "找不到javac，请先按指南安装OpenJDK17"; return 1
fi
course_javac_path=$(readlink -f "$(command -v javac)")
export JAVA_HOME="${course_javac_path%/bin/javac}"
export PATH="$JAVA_HOME/bin:$PATH"
case "${1:-course}" in
  course) course_venv="$course_root/.venv" ;;
  *) echo "本讲请选择course"; return 2 ;;
esac
if [[ ! -f "$course_venv/bin/activate" ]]; then
  echo "找不到 $course_venv/bin/activate，请按完整指南创建对应环境"; return 1
fi
source "$course_venv/bin/activate"
python --version
python -c "from importlib.metadata import version; print('PyFlink', version('apache-flink'))"
