# 全域视觉资产研究与生成引擎 V1.0

Round 1: 资产规范与 SQLite 底座。仅使用 Python 3 标准库。

运行：`cd visual-engine && python -m unittest discover -s tests -v`
构建：`python build.py`，生成 build/assets.sqlite。
数据：assets/*.json；原始数据为唯一事实来源。首批样本用于验证，不代表已完成万条资产。
