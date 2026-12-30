# 测试报告

- 日期：2026-12-30（环境日期）
- 审计基线 SHA：`7fb98e93f7715600f59330bd1ef2ba89a3cce1de`
- Python：本地 Python 3.14.10；CI workflow 配置 Python 3.12。
- 测试命令：`cd visual-engine && python3 -m unittest discover -s tests -q`

## 本地结果

| 运行 | 用途 | 测试数 | 通过 | 失败 | 跳过 |
|---|---|---:|---:|---:|---:|
| 基线审计 | 修改前现有测试套件 | 211 | 211 | 0 | 0 |
| 本批次工作树 | 加入 `test_research_audit.py` 后 | 215 | 215 | 0 | 0 |

本批次新测试覆盖审计器的记录/规范化名称重复和状态拆分、taxonomy/来源统计、损坏 JSON 明确失败、空目录拒绝。还执行了 `python3 -m compileall -q .` 和 `python3 -m json.tool` 校验审计 JSON，均成功。之后按当前 workflow 执行其测试/构建、编译、Research and brief demo、Delivery gate、Scoped batch、Creative delivery 等效命令；SQLite 生成 63 行，所有 demo JSON 可解析，全部成功。

## GitHub Actions

- 最新已知基线：Visual engine run [52804790999](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52804790999)，状态 `completed/success`，head SHA `7fb98e93f7715600f59330bd1ef2ba89a3cce1de`。测试/构建、研究 demo、delivery smoke、batch smoke、creative delivery 和 package 步骤均成功。
- 本批次审计器改动的 Actions：尚未触发/验证；不能计作通过。push 后应将真实 run ID 和结果补录。

## 覆盖范围和限制

本测试集覆盖仓库现存各模块的一些单元行为与 CI demo。测试数量不等于业务验收通过。未验证 10,000 条数据质量、专家事实审核、真实中断恢复、干净目录完整安装/UI 端到端、百万级检索性能、模型适配、视觉成品美学评估或完整 V1.0 流程。没有报告覆盖率百分比或未运行测试为通过。
