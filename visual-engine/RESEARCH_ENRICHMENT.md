# 研究来源补充
新增 3 张来源文献卡，分别关联 CX001、CX003、CX012。包含事实摘要、机制、视觉原子、转译与边界；来源链接不等于独立核验。
```bash
python research_enrichment.py --role subject=CX001 --role structure=CX003 --role material=CX012
```
输出包含每个角色的研究卡；无研究卡的资产明确返回空数组。此补充层不改变原有研究卡统计。
