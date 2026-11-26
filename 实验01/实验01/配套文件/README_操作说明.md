# 实验1操作说明

先阅读总指导书中对应的实验。

## 启动课程环境

在 Ubuntu 中，把本实验的整个 `配套文件` 文件夹复制到 `~/course-flink`，按下面的路径重命名。确认 `lab.py`、`data` 和 `scripts` 位于该目录下。首次安装或环境检查失败时，打开 [环境准备](环境与运行/01_环境准备.html)。

```bash
cd ~/course-flink/lab01
source scripts/activate.sh
python scripts/check_ready.py
```

## 基准运行

先读 `data/orders.csv`，预测各类别的最终金额。在 `lab.py` 补齐 `valid` 与 `amount`，然后执行：

```bash
python -u lab.py
python verify_outputs.py
```

`TOTAL` 行显示阶段累计。用每个类别最后出现的累计值核对 `results/category_summary.csv`。

## 独立变式

打开 `data/orders_variant.csv`，按指导书预测有效条数，并手算一个有多笔有效订单的类别。保留原始输入文件。在 `build_variant(source)` 中完成过滤、映射、分组和归约。可复用前面完成的 `valid` 和 `amount`，需要声明输出类型时可参考基准链使用的 `Types.TUPLE`。变式结果有三个字段，分别是类别、累计笔数和累计金额（分）。后两个字段分别累计订单记录数和整数分金额。

```bash
python -u lab.py --variant
python verify_outputs.py --variant
```

变式结果写入 `results/variant_summary.csv`。笔数偏差时，先区分是否漏筛了一条记录，还是把商品数量计成了订单笔数。金额偏差时，从异常类别回查各订单的数量和单价。

## 提交

提交 `lab.py`、`category_summary.csv`、`variant_summary.csv` 和填写后的实验1报告，报告内摘录实际运行输出。
