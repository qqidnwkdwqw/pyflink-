# 实验3操作说明

先阅读总指导书中对应的实验。

## 启动课程环境

在 Ubuntu 中，把本实验的整个 `配套文件` 文件夹复制到 `~/course-flink`，按下面的路径重命名。确认 `lab.py`、`data` 和 `scripts` 位于该目录下。首次安装或环境检查失败时，打开 [环境准备](环境与运行/01_环境准备.html)。

```bash
cd ~/course-flink/lab03
source scripts/activate.sh
python scripts/check_ready.py
```

## 设置并运行

阅读 `data/replayed.jsonl` 和 `data/users.csv`，先按指导书预测重发去向和两个窗口的金额。在 `lab.py` 选择 `KEY_FIELD` 和 `WINDOW_SECONDS`。

```bash
python -u lab.py
python verify_outputs.py
```

先从 `results/routes.jsonl` 核对同一订单第一次到达与重发的去向。再从 `accepted.jsonl` 查保留订单的时间和地区，按窗口将 `window_summary.csv` 中的地区行相加。核对窗口总额与保留明细总额。

## 提交

提交 `lab.py`、`routes.jsonl`、`accepted.jsonl`、`window_summary.csv` 和填写后的实验3报告。报告内摘录实际分类或窗口输出。
