# 在Ubuntu中source本文件，沿用课程已验收环境。
if [ -z "$BASH_VERSION" ]; then return 1; fi
course_env_dir="$HOME/course-flink/.venv"
if [ ! -f "$course_env_dir/bin/activate" ]; then echo "先按环境指南创建课程.venv"; return 1; fi
source "$course_env_dir/bin/activate"
course_javac_path=$(readlink -f "$(command -v javac)")
export JAVA_HOME="${course_javac_path%/bin/javac}"
export PATH="$JAVA_HOME/bin:$PATH"
