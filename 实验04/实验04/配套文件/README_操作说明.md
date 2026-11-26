# 实验4操作说明

先阅读总指导书中对应的实验。

## 配置并生成

用现有 Python 打开本实验目录，确认 `lab.py` 与 `data` 同层。按指导书预测公开范围，在 `lab.py` 填写 `MIN_COUNT` 和一个尚未使用的 `OUTPUT_NAME`。下面以 `public-r01` 为例，核验命令使用你实际填写的目录名。若终端使用 `python3`，两条命令使用同一解释器。

```bash
python lab.py
python verify_outputs.py --output results/public-r01
```

打开本轮 `results/目录名/public/report.html`。以 `internal` 的汇总为对账起点，核对 `public` 两张图分别使用了哪些订单、各自的金额合计，以及两份公开 CSV 的字段。

## 提交

提交 `lab.py`、本轮 `public` 中的报告页面及两份 CSV，以及填写后的实验4报告。`internal` 供现场对账。
