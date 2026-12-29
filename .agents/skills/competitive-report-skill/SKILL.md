---
name: competitive-report-skill
description: 将已核对的竞品研究、旅程或对照证据制作成单文件、纵向滚动的 HTML 查阅报告，用于快速对齐和设计讨论。不做新研究、补分或全屏翻页汇报。
---

# 竞品分析查阅报告

接收已经核对的发现、任务条件和可分享的原图。只负责呈现，不补造结论、分数、情绪和产品截图。只讨论方向时不写文件；要求全屏翻页时回到[交付场景选择](../competitive-analysis/references/visualize.md)。

## 从记录生成

本 Skill 提供查阅版的模板、导航、证据交互和样式。与同级 `competitive-analysis` 的记录校验、评分和 HTML 适配脚本配套使用。读取[记录与素材说明](../competitive-analysis/references/delivery.md)。令 `VISUAL` 指向本 Skill 目录：

```sh
python3 -B "$VISUAL/../competitive-analysis/scripts/review.py" review.json --format read --html report-v1.html --summary "已核对的核心判断" --image E1=截图.png
```

只按已批准的证据 ID 重复传入图片。缺记录时可直接沿用用户既有内容与交互，按下面规则编排，不必为套用脚本虚构字段。已有定制 HTML 优先局部修改，保留未改的原件和链接。

## 阅读顺序

1. 采用 [滚动模板](assets/task-report.html) 的冷灰底、透白内容区和蓝紫交互色。开头放决策、场景限制和可跳转的关键发现，正文自然向下滚动。保留顶部任务导航，不做整屏吸附。
2. 有旅程时按 [旅程样式](assets/journey.css) 展示阶段、行为、触点与任务支持度，展开子旅程；点热力图中的分数核对[检查项](assets/metrics.css)。只提供定性材料时直接呈现对照，不补空分数。
3. 在每个判断附近按对象并列图文，支持标注和无标注原图切换；文档与视频标到章节或秒数，保留证据类型、局限、设计条件和验证方法。窄屏自然堆叠。
4. 多章节研究按[内容选型](../competitive-analysis/references/visualization-framework.md)组织场景与触点，用同页锚点替代拆散的子文件。证据和建议分开，不把设计示意当作实际观察。
5. 保留按任务顺序查阅的全部判断。已有 design.plan 时，在对应发现下展示策略、优先级与理由、逐步操作和反馈，标“设计示意 · 待验证”。核对 `#plan-判断编号` 能定位，窄屏可按顺序读完；不拿建议流程给竞品打分。

验收时断网打开文件，检查首屏结论、场景跳转、热力图到评分、截图解码与放大、标注落点、窄屏和打印。仅输出用户要的版本；先给可打开的 HTML 链接。
