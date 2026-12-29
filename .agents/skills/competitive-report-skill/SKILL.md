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

1. **先说清问题。** 用[滚动模板](assets/task-report.html)的冷灰底、透白内容区和蓝紫强调色。开头用短标题、核心判断和适用条件说明谁在做什么、建议先改哪里。顶部目录只做页内跳转，正文连续滚动，不用 Tab、轮播或逐项折叠承载必读信息。
2. **先总后分。** 有旅程时，第一个主体章节是[用户旅程](assets/journey.css)，不能把首页或某个产品的详情提前。按用户行动排步骤，各家同一任务上下对齐，直接放可放大的真实页面缩略图、行为与绕路、[KEI](assets/metrics.css)、痛点和机会。多步阶段直接列出全部触点，可跳到对应正文。按[评分规则](../competitive-analysis/references/rubric.md#查阅版如何显示汇总)常显任务汇总和每步结果。没有实测情绪不画情绪线，纯定性不补分。
   **用户行为**直接展示[已核对的动作](../competitive-analysis/references/journey.md#用户行为拆解)，不同路径按产品分行。保留选择、绕路、回退和中断，不压成阶段摘要，不折叠、截断或补齐条数。
3. **每步回到真实页面。** 用一句用户问题带出双方的路径；在同一位置并排放同状态的完整视口，紧邻得分、标注、图解和出处。转折多时继续向下展示其他关键画面。读完应能指出“从哪里来、这里点什么、到了哪、为何影响下一步”。缺图、未实测、材料冲突就地说明。窄屏可堆叠，不能把另一家藏起来。
4. **集中试用建议。** 每条准备采纳的界面改动由对应发现链接到 `#plan-判断编号`，Demo 能返回原对照。按[建议与交互 Demo](../competitive-analysis/references/delivery.md#建议与交互-demo)使用任务本身的对象、字段、文案和状态，配合[样式](assets/proposal.css)和[离线操作](assets/proposal.js)。多个方案、分支、反馈都常显。用户不点按钮也能看懂；点击只模拟实际操作，不能把建议当证据。
5. **末尾复核。** 只把计算过程和逐条记录收进一处附录；点分数直达本步依据。局限、关键反例和影响决策的条件保留在正文。非旅程研究按[内容选型](../competitive-analysis/references/visualization-framework.md)组织，不硬套旅程。

验收时先断网，从头滚动一次，不点击能否看懂完整任务、证据、判断和建议？再检查总览到触点、分数到依据及返回、原图解码与缩放、标注落点、Demo 操作与重置、窄屏和打印。只交付用户要的版本，先给 HTML 链接。
