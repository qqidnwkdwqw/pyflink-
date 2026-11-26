# 实验2操作说明

先阅读总指导书中对应的实验。

## 启动课程环境

在 Ubuntu 中，把本实验的整个 `配套文件` 文件夹复制到 `~/course-flink`，按下面的路径重命名。确认 `lab.py`、`data` 和 `scripts` 位于该目录下。首次安装或环境检查失败时，打开 [环境准备](环境与运行/01_环境准备.html)。

```bash
cd ~/course-flink/lab02
source scripts/activate.sh
python scripts/check_ready.py
```

## 填写两个位置

在 `valid_amount` 中实现金额要求。先用金额 1 分、上限 100000000 分、布尔值和字符串各推一遍，确认边界及类型判断都符合题意。

阅读 `UPDATE_ASSIGNMENT` 拼入的 SQL。冲突行由 `user_id` 定位，待插入的新值在 `excluded` 上。自行写出两个更新赋值，使已有行的笔数和金额采用本轮完整汇总。

## 运行与核对

```bash
python -u lab.py
python verify_outputs.py
```

按顺序检查 `results/clean.jsonl`、`dirty.jsonl`、`user_stats.csv` 和 `serving.db`。从异常文件中选一条消息，查明在哪一层被拒绝。再选一个用户，把手算、SQL 汇总和两次写入后的数据库结果对齐。若结果偏差，先从最早出现差异的输出定位。

## 提交

提交 `lab.py`、四份结果文件和填写后的实验2报告。报告内摘录实际分流或核验输出。
