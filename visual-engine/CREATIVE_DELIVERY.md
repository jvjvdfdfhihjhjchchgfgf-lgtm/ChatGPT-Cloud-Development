# 创意交付入口
在 visual-engine 目录运行：
```bash
python creative_delivery.py examples/creative-delivery.json --output build/delivery
```
生成 concepts.md（可复制提示词）与 concepts.json（角色、来源、覆盖缺口）。输出目录不得已有同名文件。支持 subject、profile、keywords、count、goal。当前依赖关键词排序与固定模板，不提供独立事实核验或审美评分。未关联研究卡的资产在 unlinked_assets 中列出。
