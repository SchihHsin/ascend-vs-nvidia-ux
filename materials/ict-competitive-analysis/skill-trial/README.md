# 竞品分析 Skill 实施与小样本验证 · 2026-12-23

本次实际改动在 [项目级 Skill](../../../.agents/skills/competitive-analysis/SKILL.md)，不是给旧版追加一段提示词。没有替换其他仓库、全局安装或修改汇报。结果仅代表一次受控的 Agent 试用，不是圈员试点。

## 怎么试用

在此项目的新会话中选择 `$competitive-analysis`，或明确指定上面的 SKILL.md；不要指向旧材料目录。示例：

> $competitive-analysis new 我们在改值班工作台，要定哪些异常只提示、哪些需要人工处理。先给可供业务方圈选的对象，等确认再搜集。

> $competitive-analysis continue 课程建议原字保留。只改论坛，给入口旁加一句说明，更新验证办法。

其他项目可把 [独立压缩包](../../../output/competitive-analysis-qcc.zip) 解到项目的 `.agents/skills/`（Codex）或 `.claude/skills/`（Claude Code），确保下一层是 `competitive-analysis/SKILL.md`。原有同名版本请先备份，勿叠放。脚本要求 Python 3.9+；本地视频抽帧另需 FFmpeg，字幕定位和其他脚本不需要。包内没有测试题、业务数据或视频。包校验值 SHA-256：`eaa190e0c4c27033957e13c3fc6f5cc57c7214147f24f106ddd26a40df7c5fec`。

## 版本和方法

- 基准：[上游 main 对应提交](https://github.com/lw176446/competitive-analysis-skill/tree/0d47f3354f5b1a9ecd148729cc10b347c5609fa2) 中 competitive-analysis.zip 内 `competitive-analysis v5/.claude/skills/competitive-analysis`。原入口 SHA-256：`773f5e7ac736e71320aa79fa86adbe017b5ffaf1cb34e59946bd201fac2abe5f`。没有使用本地旧稿或此前的 fast 实验结果。
- 新版：本项目 `8408843`，入口 SHA-256：`2bd722b72d15398113dd0841672dd53aee436493c4608a703720825521cf694d`。快查结束后又补了本地字幕定位和媒体说明，入口不变；快查题不含视频，媒体工具另测。
- 两个独立会话按指定版本完整读取入口，用 query 各做一组三题。题面、顺序、原始截图、文档摘录和交付要求相同。通过匿名标号交给两名独立 Agent 核对，评审次序相反，不告知版本。每题四项全部满足才算通过。两次判断一致。可查 [题面](cases.md)、[预先明确的标准](criteria.md)、[原答、起止时间和逐项评分](answers.json)。

| 快查任务 | 原版 | 项目版 | 核对结果 |
|---|---:|---:|---|
| 运维告警选例 | L 4/4 | T 4/4 | 都区分同业和跨行业参考，标出不可套用的规则。 |
| 开发者迁移资料入口 | D 4/4 | Y 4/4 | 都找到正确导航和目标位置，未把静态截图当作实测跳转。 |
| 处置接手 | M 3/4 | B 4/4 | 原版点击后即显示接手时间和故障持续。新版把认领成功与故障状态分开，监测数据缺失时显示未知。 |
| **首轮通过** | **2/3 题** | **3/3 题** | 只有一道题的一项差异，不代表稳定提升。 |

三题合计用时 **61.103 秒 vs 60.840 秒**，从工具返回题面与版本路径的 UTC 时间，到首次写完三条回复的文件修改时间，含读 Skill、核图、作答；无选题沟通、开放检索、评审或返工。每版仅一次，运行调度、模型采样和工具延迟都可影响计时，不能据此认定提速。评审也不是实际业务采纳。

## 从接题到局部修订

两版各另开会话执行 new → continue。仅提供两张未标注的导航图，指定桌面访客找课程、向社区求助，仅首层，无需展开菜单。每项给具体建议和验证办法，已确认范围和看图授权。初稿后给相同评审：保留课程原句，论坛不改名，旁边加说明并更换验证方法。确认由测试主持方模拟，不代表真实业务验收。

- 上游：[初稿](workflow/upstream-v1.md) → [修订](workflow/upstream-v2.md)。保留课程原句，调整社区说明和测试。
- 项目版：[初稿](workflow/report-v1.md) → [修订](workflow/report-v2.md)。课程判断 F1、范围和全部四条证据未动；只改 F2 的条件、建议、备选和验证，表外同步版本状态和测试说明。对照 [初稿索引](workflow/review-v1.json) 与 [新版索引](workflow/review-v2.json)，不带授权参数检查会拒绝，仅授权 F2 后通过。检查器不替代人工看图和报告原文复核。

两版都完成了定向修改。留档时仅把报告内本机链接改为仓库相对链接。确认等待和启动条件不同，未比较这轮用时。

## 复核方法

在仓库根目录执行：

```sh
python3 -B materials/ict-competitive-analysis/skill-trial/verify.py
python3 -B -m unittest discover -s materials/ict-competitive-analysis/skill-trial/tests -v
```

第一条复算已记录分数和用时、检测锁定内容；不重新生成答案。第二条共 21 项，本轮使用临时 FFmpeg 全部通过；未安装时 4 项视频测试会跳过。字幕和视频使用临时合成夹具，不是产品取证。尚未验证在线受限视频、跨行业开放搜集的命中率或 HTML 可视化效果。

下一步由六位设计师各做一对难度相当的真实课题，现行方式沿用各自日常 AI 和可用 Skill，改进方式使用项目版。交叉安排顺序、统一验收，按 [计时说明](../../../.agents/skills/competitive-analysis/references/delivery.md) 记录收到需求至验收交付的工作时段，包括必要等待和返工。全部配对完成后才判断平均完整分析时间是否缩短 30%。
