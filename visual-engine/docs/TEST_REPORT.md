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

- 基线：Visual engine run [52804790999](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52804790999)，状态 `completed/success`，head SHA `7fb98e93f7715600f59330bd1ef2ba89a3cce1de`。
- 本批次：Visual engine run [52809096757](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809096757)，状态 `completed/success`，head SHA `ca19d69979f28626a706a6aa4b2b33811794b66a`。完整 suite 为 215 tests；构建/demo/smoke/package 全部步骤成功。
- Actions artifact `visual-engine-development`，ID `18265675411`，357,142 bytes，当前未过期，显示到期 `2027-01-06T18:05:35Z`；这是 7 天临时开发构建物，不是最终 V1.0 发布包。
- Run `52809096757` 下载检查：ZIP SHA-256 `781038882de8d13e8598959ab54cd379ac0d1cdce88722e14673b4734e57130d`，`unzip -t` 成功，但包含运行生成的 `build/` 与 `__pycache__/`；因此修正 workflow 打包。
- 第一次打包修正版 commit `998281e91f5a37da1cd6dec3feeeb7370777aeee` 的 run [52809437474](https://github.com/jvjvdfdfhihjhjchchgfgf-lgtm/ChatGPT-Cloud-Development/actions/runs/52809437474) `completed/success`，215 tests；artifact ID `18265506119`，125,294 bytes，到期 `2027-01-06T18:07:20Z`。下载 ZIP SHA-256 `9255d8b91325a850aa5a35b1f90470560f3eff0a24c67c44bfa525091a15f3fc`，147 entries，`unzip -t` 成功且无 `build/`、`__pycache__/`、`.venv/`、`.env`；但路径重复为 `visual-engine/visual-engine/`，干净提取测试因此失败（tests 目录不在预期层级）。
- 最新未推送 workflow 修正移除多余 `--prefix` 并断言单层目录。其本地 Git archive 解压验证通过：215 tests、SQLite 构建 63 行、审计、搜索、角色概念交付、creative delivery 和 UI CLI help 均通过。需 push 后再次验证 Actions/artifact。
- Runner 输出 Node.js 20 deprecation annotation；checkout/setup-python/upload-artifact 步骤被 runner 强制切换到 Node.js 24，当前 run 成功，后续需跟踪依赖版本迁移。

## 覆盖范围和限制

本测试集覆盖仓库现存各模块的一些单元行为与 CI demo。测试数量不等于业务验收通过。未验证 10,000 条数据质量、专家事实审核、真实中断恢复、干净目录完整安装/UI 端到端、百万级检索性能、模型适配、视觉成品美学评估或完整 V1.0 流程。没有报告覆盖率百分比或未运行测试为通过。
