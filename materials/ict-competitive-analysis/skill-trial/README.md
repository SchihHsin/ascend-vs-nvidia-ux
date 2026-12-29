# 竞品分析 Skill 试用与验证

同一份研究记录可以有两种读法：设计师按任务逐步核查，业务负责人从待定的设计决策看起。试用包演示如何把发现转成可验证的交互方案，并按听众重新组织内容。**完整分析时间缩短 30% 是试点目标，尚无圈员配对实测结论。** 文末保留此前版本的试验记录。

## 安装与使用

下载 [竞品分析试用包](../../../output/competitive-analysis-qcc.zip)，解压到项目的 `.agents/skills/`（Codex）或 `.claude/skills/`（Claude Code）。先备份旧版，再将下列两个目录**并排放置**，不要嵌套或覆盖混装。本仓库已包含两者，无需再次安装。

- [competitive-analysis/SKILL.md](../../../.agents/skills/competitive-analysis/SKILL.md)：从接题到交付的主入口，负责分析和选择报告形式。
- [competitive-report-skill/SKILL.md](../../../.agents/skills/competitive-report-skill/SKILL.md)：把已核对的分析制作成纵向滚动的查阅版 HTML，保留原图和评分依据。

压缩包 SHA-256：`9cd34966b49c4f7ce231a28c87852a4d86a5b8d2a7506aa6aedfd7ca432a4142`。包内含示例、指标定义、脚本、查阅模板和许可，不含业务资料、访谈、原图、视频或外部汇报模板。

脚本需要 Python 3.9+，仅本地视频抽帧需要 FFmpeg。正式汇报另按[转版说明](../../../.agents/skills/competitive-analysis/references/visualize.md)准备 [report-ppt-skill 指定公开版](https://github.com/SchihHsin/report-ppt-skill/tree/a36cbff394ce616a306777108a9ec22089a59961)的 `assets/deck-template.html`。模板须通过版本校验，不使用本机同名定制版。两种成品均可离线打开。

### 五项改进如何试用

1. **AI 先读业务资料，再与业务方确定对标范围。** 需求还不明确时，先给有出处的差异示例，设计师初筛后请业务方圈选。除了直接竞品，也可以对照现有流程、行业规范或具体做法，逐项说明哪些环节可比。
2. **按任务找证据，标出复核位置。** 产品需要采购时，先定位演示视频中的操作时刻、关键帧和手册章节；有授权环境再实操。区分画面指引、视频回放与实际操作，同一段录像及其截图不算两份独立证据。
3. **分层解释差异，按需量化。** 让 AI 推荐与业务问题有关的分析层次和检查点，设计师确认后再逐步走查。区分观察、推测和建议。关键体验指标（KEI）仅用于试评任务支持度，未知不计零，不可比不汇总。
4. **把关键发现转成交互方案。** 在 `design.plan` 中说明策略、优先级及理由，用“当前状态 → 用户操作 → 界面反馈”展示拟议改动。写清适用条件、条件不成立时的替代做法，以及与现状对比时观察什么。方案标为待验证，不计入竞品评分。
5. **根据交付场景重组内容。** 查阅版按任务保留全部判断。汇报版先回答听众要做的决定，再展示关键发现、设计方案和备查依据。沿用原始证据、评分与限制，按当前受众重新核对图片授权。

在项目中新开会话，按需要选择以下指令：

> $competitive-analysis new 我们在改运维工作台的报表导出流程。先读已有资料，看看哪些产品或流程能帮我们判断何时显示下载入口。给出初步例子，等确认再深入搜集。

> $competitive-report-skill 把已确认的分析记录做成滚动查阅版，供设计师核对每条建议和原图。

> $competitive-analysis visualize 用同一份记录给报表产品负责人做评审汇报。先讲何时显示下载入口，保留权限限制、异常情况和验证办法。只生成翻页版。

> $competitive-analysis continue 课程建议原字保留。只改论坛，给入口旁加一句说明，更新验证办法。

### 用同一条发现验证两种交付

AI 根据[研究记录](../../../.agents/skills/competitive-analysis/assets/example.json)另写[汇报提纲](../../../.agents/skills/competitive-analysis/assets/story-example.json)，不用业务方填写 JSON。提纲写明听众（`audience`）、要做的决定（`decision`）和主张（`takeaway`），在 `main` 中按讲述顺序列出原判断编号、标题和对决策的影响。影响取舍的反例也要选入；未选判断的详情和图片不会进入汇报。脚本检查编号，整理者仍须对照原文核实措辞。

进入解压后的两个 Skill 所在目录运行。最后一条要求 `PUBLIC` 指向上述公开版根目录。`--story` 只用于翻页版，不能与 `--focus` 或 `--summary` 同用。示例是虚构记录，没有附图；出现“E1 未附图”的提示符合预期。重复运行请换用新的输出文件名。

```sh
python3 -B competitive-analysis/scripts/review.py competitive-analysis/assets/example.json --brief
python3 -B competitive-analysis/scripts/review.py competitive-analysis/assets/example.json --format read --html read.html
python3 -B competitive-analysis/scripts/review.py competitive-analysis/assets/example.json --format deck --deck-template "$PUBLIC/assets/deck-template.html" --story competitive-analysis/assets/story-example.json --html deck.html
```

- **查阅版**：打开 `read.html#plan-F1`，核对提交请求、查看进度、下载文件三步的界面反馈。向上查看原证据：甲的截图只到提交，乙的手册描述完成后，不能据此认定甲没有下载入口。
- **汇报版**：打开 `deck.html`，首页应先回答何时显示下载入口。检查方案是否要求文件就绪且权限有效，是否交代不满足条件时的做法。验证时与原提示对照，记录就绪前重复提交次数和就绪后成功下载人数，另测生成失败及权限撤销两种情况。

本轮核验：压缩包解压后 44 个文件与项目源文件逐一一致；示例查阅版和 8 页汇报版均已离线打开，目录定位、翻页、概览和全屏可用。项目 92 项回归测试通过。以上只验证工具和示例，不代表设计方案已生效或业务工时已缩短。

## 圈员试点：从收到需求计到业务验收

1. **确定六对课题。** 页面入口、运维处置、状态反馈各两对。每位设计师带两道未做过、难度相当的题，分别使用日常方式和改进方式；每组两人交换先后顺序。两边均可用 AI，统一模型版本、资料权限、交付形式和验收标准。
2. **记录六段投入。** 按[计时说明](../../../.agents/skills/competitive-analysis/references/delivery.md#可选试点记录)记录接题、选例、收集、对照、建议、交付的起止，标出重选、补查、重写建议和重新排版的用时。计入必要等待和返工，重叠只算一次；排除休息、无关工作和单独制作设计方案的时间。
3. **核对交付质量。** 每题留下需求、确认记录、证据、初稿、反馈、终稿和工具版本。隐去使用方式，由另一位圈员复核证据，业务方判断建议能否采用。退回后继续计时至验收交付，保留较慢和异常课题。
4. **按完整时间判断效果。** 六对全部验收后，按 `1 − 改进方式平均用时 ÷ 现行方式平均用时` 判断是否缩短 30%。另核对采纳、返工、复核与维护投入。KEI 评分、Agent 问答轮次、Token 和生成速度均不折算成圈员工时。见[实测清单与复核方法](../../../reports/ict-competitive-analysis-qcc-verification.md)。

## 历史试验：导航体验 HTML

- [原版 v5 · 导航体验对比](workflow/upstream.html)：使用上游 visualize 将已审的原版 v2 分析稿制作为四屏报告。
- [项目版 · 导航体验对比](workflow/project.html)：以“交付正式报告”继续已确认的新版 v2 分析，未额外指定格式。新版默认生成单文件 HTML，保留两条判断与四个证据位置。[v3 记录](workflow/review-v3.json) 仅在原范围中撤销上一轮“不做可视化”的限制。

两版都可离线打开、放大原图。当时的项目版在浏览器验收后将摘要精简至设计建议，把限制和共同测试条件移至页尾，并用当时的脚本复现最终页。检查桌面 1440×900、1280×720 与手机 390×844 的原图加载、锚点、缩放关闭和横向溢出。两份 HTML 复用各自的修订稿，不把生成网页的工作量计入前一轮三道快查的时间，也不据此评估提效。

[操作标注示例](workflow/project-annotated.html)沿用原有两项判断，给找课程、找论坛两种任务标出建议入口。点击图片可核对无标注原图。[v4 记录](workflow/review-v4.json)仅增加截图选区和操作标注。箭头是基于静态截图的模拟指引，不代表用户实测，不改变前两版报告、评分和用时。

正式任务与修订默认交付 HTML。下方 Markdown 和 JSON 为此前验证记录，保留用于审计与复核。

## 既有评估与原型走查

### 通用旅程评估 · v0.2 试行

打开 [旅程评估手册](../../../reports/ict-competitive-analysis-experience-metrics.html)。填写角色、起点、目标、用户动作与完成标准（也可填入示例），点「复制任务给 Skill」。AI 在取证前按适用维度给出具体检查点，确认后逐家实走。无需预选领域。六个维度和计分边界见[方法说明](../../../.agents/skills/competitive-analysis/references/rubric.md)。

[新版计算运维示例](../../../reports/ict-competitive-analysis-compute-ops/journey-method.html)用原型走查的原始证据演示四个维度的等权复算：[检查计划](../journey-trial/method-plan.json)随每一步改变需要辨认的对象和读数。分差来自任务连续性；版本间分母不同，不能把分数变化解释成效率提升。这是已有记录的复算，不是新一轮真实用户测试。

先按下文的 replay.cjs 取得原型记录和截图，再运行：

```sh
python3 -B .agents/skills/competitive-analysis/scripts/journey.py --plan materials/ict-competitive-analysis/journey-trial/method-plan.json
python3 -B materials/ict-competitive-analysis/journey-trial/method.py /tmp/ops-walk --output /tmp/ops-walk/method.html --record /tmp/ops-walk/method.json
python3 -B .agents/skills/competitive-analysis/scripts/journey.py --record /tmp/ops-walk/method.json --plan materials/ict-competitive-analysis/journey-trial/method-plan.json
```

### AI 可观测体验指标 · 2026-12-27 · v0.1

[打开指标手册与计算运维试评](../../../reports/ict-competitive-analysis-experience-metrics.html#cases)。仅作案例参考。在四个领域、24 个可选触点中选取指标，点「复制整条旅程」或「仅复制本步」。算子开发按[参考报告](../../../reports/ascend-vs-nvidia-operator-learning-subjourney.html)的七阶段展开，第二阶段“上手引导”下钻五步。11 项通用、32 项领域指标的定义与程序共用同一套 [指标库](../../../.agents/skills/competitive-analysis/assets/metrics/)，详见 [评分口径](../../../.agents/skills/competitive-analysis/references/metrics.md)和[连续走查](../../../.agents/skills/competitive-analysis/references/journey.md)。

沿用 [计算运维的原证据](../compute-ops/review-v2.json) 与 B 版原图，仅新增 [F2 观察记录](../experience-metrics/ops-F2.json)。O03 两方均 4/4；O04 在所示连接面板中 Cisco 0/2、NetQ 2/2。O05、G04 缺专门的 PFC 数据和操作过程，共同可测 2/4，不出均分。另一次隔离试用仅给业务问题和两张原图，AI 选项与判定一致。单次复现不代表已完成人工校准，也不回填 A/B 原始结果。

在仓库根目录运行：

```sh
python3 -B .agents/skills/competitive-analysis/scripts/ux_metrics.py --domain ops --step 2
python3 -B .agents/skills/competitive-analysis/scripts/ux_metrics.py --record materials/ict-competitive-analysis/experience-metrics/ops-review.json
python3 -B materials/ict-competitive-analysis/experience-metrics/build.py --check
```

最后一条去掉 `--check` 可离线更新手册和试评 JSON。当时共 70 项回归测试，其中 5 项新增测试覆盖操作标注与评分隔离。

### 计算运维 · 按用户旅程逐步核对

- [AI 操作两份本地原型](../../../reports/ict-competitive-analysis-compute-ops/journey.html)：只比较两份报告中模拟拓扑的交互。约定按 B→S、S→A、A→H1、B→H2 核查，优先从详情继续。每版都点 4 次，详情能直达的次数分别为 3、1。评分按 G03 读数、G04 操作数、G11 当前区域直达等权试算，不是诊断速度、用户满意度或 Skill 前后版本评价。见[逐步记录](../journey-trial/trace.json)。
- [Cisco / NetQ 公开资料还原](../../../reports/ict-competitive-analysis-compute-ops/journey-public.html)：三个阶段八项检查，仅两项可比，不画阶段分。原图取自 B 版归档，与原型走查分开。

复现：需 Python 3.9+、Node.js、Playwright 和 Chromium；可用 PLAYWRIGHT_PATH 指定模块、CHROME_PATH 指定浏览器。下列输出用新的临时路径，生成后核对原图。操作轨迹与归档不一致时须重审，不能拿旧判读套新页面。

```sh
python3 -B .agents/skills/competitive-analysis/scripts/journey.py --domain developer
node materials/ict-competitive-analysis/journey-trial/replay.cjs /tmp/ops-walk
python3 -B materials/ict-competitive-analysis/journey-trial/build.py /tmp/ops-walk --output /tmp/ops-walk/journey.html --record /tmp/ops-walk/review.json
python3 -B .agents/skills/competitive-analysis/scripts/journey.py --record /tmp/ops-walk/review.json
python3 -B materials/ict-competitive-analysis/journey-trial/public.py --output /tmp/ops-walk/public.html
```

### 计算运维 · 图文修订

[B 版修订稿](../../../reports/ict-competitive-analysis-compute-ops/b-v2.html) 复用 [B 初稿](../../../reports/ict-competitive-analysis-compute-ops/b-v1.html) 的六张原图和模拟拓扑。按三个问题各展示两张图，局部放大可切回原图，文档默认收起，证据局限常显。这是盲审后根据读者反馈做的版式修订，不回填 [A/B 实验](../../../reports/ict-competitive-analysis-compute-ops/index.html) 的轮数、用量或分数。实验时的 Skill 见提交 `da48eaa`，图文修订见提交 `481fd20`。

在图文修订版本的仓库根目录运行 `python3 -B materials/ict-competitive-analysis/compute-ops/render_b_v2.py`，用 [核对记录](../compute-ops/review-v2.json) 和 B 初稿离线复现；默认核对已有成品，不覆盖。可在命令末尾追加新的输出文件名。当时回归共 29 项，其中 8 项为 HTML 测试；附图检查以每个分析项为单位，覆盖重复引用、选区、文档和缺图说明。

## 2026-12-23 快查：版本和方法

- 基准：[上游 main 对应提交](https://github.com/lw176446/competitive-analysis-skill/tree/0d47f3354f5b1a9ecd148729cc10b347c5609fa2) 中 competitive-analysis.zip 内 `competitive-analysis v5/.claude/skills/competitive-analysis`。原入口 SHA-256：`773f5e7ac736e71320aa79fa86adbe017b5ffaf1cb34e59946bd201fac2abe5f`。没有使用本地旧稿或此前的 fast 实验结果。
- 快查时的项目版：本项目 `8408843`，入口 SHA-256：`2bd722b72d15398113dd0841672dd53aee436493c4608a703720825521cf694d`。快查结束后又补了本地字幕定位和媒体说明，入口不变；快查题不含视频，媒体工具另测。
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

第一条复算已记录分数和用时、检测锁定内容，不重新生成答案。第二条在早期快查版本有 27 项（含 6 项 HTML 测试），当时使用临时 FFmpeg 全部通过；试用包对应的 `f07b98b` 版本有 81 项。未安装 FFmpeg 时 4 项视频测试会跳过。字幕和视频使用临时合成夹具，不是产品取证。尚未验证在线受限视频或跨行业开放搜集的命中率。
