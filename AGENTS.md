# AGENTS.md

本文件指导 Codex 在此目录工作。**用中文交流。**

## 本项目｜独立任务默认新开对话

- 用户已明确要求：一旦授权**试跑或重跑 Skill、试用新方法或场景、从零梳理或重构逻辑、独立出方案或盲评**，主对话主动新建侧栏独立对话执行，不等用户再说“新开”。不继承主对话，不把旧会话追加、分叉或子 Agent 当作新对话。Before / After 各开一个，互不看答案。
- **先判断是否已授权执行，再决定在哪做。** 讨论、澄清、查进度、主审核验和常规技术自检留在当前对话；原任务连续返修可由原执行对话接续。只同意讨论或修改，不代表同意试跑。用户本轮另有指定时以最新要求为准。
- 主对话核实实际启动后告知对话名和分工，负责跟进、评审、退改、汇总。若无法新开，明确说明，不擅自改为本对话试跑。

## 竞速圈 QCC｜派工与评审（优先于下文历史版本记录）

- **整体逻辑重构每轮都推送。** 原执行对话维护本地文字稿和附录，主审每轮收稿核对后，将逐页策划与查证、选策逻辑同步到 `materials/ict-competitive-analysis/qcc-logic/`，单独提交并推送到本仓库 `origin/main`，核验远端提交。此仓库公开，保留 `qcc-v3/` 本地隔离，不上传个人记录、原始资料、演练原件、竞稿或备份。只提交本轮相关变更。
- **主审收稿后先按现场顺序读一遍。** 暂时遮住附录，检查本页能否直接讲清问题、图中的证据和下一页的理由。原因在鱼骨、筛选、验证与选策中沿用同一句短名，内部编号只留底稿。核对默认画面、切换明细和口播，查图形有无暗示错误的加总、排序或因果关系。再逐条回查原件，明确不同批次、统计单位、交付条件和证据限制。
- **主对话统筹、评审，独立对话负责具体执行。** 主审派工前、收稿及复审时先读本地 `qcc-v3/review/standards.md`（用户提供的评分表与路线图）和 `qcc-v3/review/reviewer.md`（评审办法）。原表仅保存在本地；缺失时找回用户原始材料，不凭记忆代拟评分。讨论、定案、改稿和试跑分别按授权执行。
- **独立首稿例外：只用指定原始资料，从零梳理。** 不继承讨论，不给或读取项目旧稿、现稿、目录、笔记、主审手册及既有结论，也不安排“最后再看旧稿”。以下历史版本信息不作首稿输入。保留首稿，主审收稿后再独立对照原表、案例和已确认讨论，补漏并保留有证据的不同意见。
- **按条验收**：对策按适用课题类型，成果单独评审。记录每条依据、缺口、返修要求与复核结果。按主要症结追查全部候选原因，先筛选、再验证；逐因比较对策，逐项核对实施与效果，并查整体效率、巩固期和反省。工具看适用性与用法，不以数量计分。演练不是实测，缺证据不判达标。

## 这个目录是什么

**昇腾官网 vs 英伟达官网 · 开发者基础体验竞品分析**的工作区(由 competitive-analysis skill 产出)。视角 = **UX 体验旅程型**:以「开发者从第一次到官网到真正跑起来」为主线,把两边开发者门户拆成 **6 阶段 × 24 触点**,逐触点实跑取证、给差异分析 + 「昇腾该怎么做」改进建议,并按责任部门归堆。

> 原先寄居在 `../cann-dashboard/` 仓内,2026-06 拆出独立成项目(产出类型不同、截图素材几十 MB、生命周期独立)。**与 cann-dashboard 是两套独立东西**;只是沿用了它的浅色通透视觉皮肤。无构建系统、无后端、无依赖。

## 目录结构(沿用 skill 的数据层约定)

```
reports/
  ascend-vs-nvidia-2026-06-13-visual.html   ← 主交付物:单文件楼层滚动可视化报告
  ascend-vs-nvidia-2026-06-13-v1.md         ← Stage3 文字版报告(早期版,未含责任归属/最新取证计数)
  ascend-community-user-journey.html        ← 单边分析:昇腾社区开发者用户体验旅程
materials/ascend-vs-nvidia/
  screenshots/        27 张真实截图 + 5 张「按重点裁」的区段图
  visual-analysis.md  截图视觉解析
  failed-links.md     取证失败/反爬记录
tracking/ascend-vs-nvidia.md   竞品跟踪表(旅程定义、进度)
```

## 昇腾社区单边体验旅程(2026-07)

`reports/ascend-community-user-journey.html` 是不含 NVIDIA 对照的单文件 HTML 报告。它保留既有报告的浅色通透视觉、概览→旅程→触点→综述→行动机会架构，但只分析昇腾社区自身的开发者体验。

- **一级阶段固定为用户指定的三项**:感知学习 / 开发实践 / 成长反馈。不要换回旧的 7 步生命周期口径；7 个连续动作(找到方向、建立首跑、配置环境、改代码查资料、工程接入验证、排错求助、沉淀进阶)只用于解释三个阶段内部的旅程。
- **取证**:复用 `materials/ascend-vs-nvidia/screenshots/` 中的昇腾真实页面，触点卡为单边结构:用户原话→截图来源→当前体验→体验断点→优化机会，不含分数或 NVIDIA 栏。
- **当前结论**:感知学习已有角色路径和在线实验的首跑长板，但学习成功没有交给下一任务；开发实践的最大摩擦是文档、样例、工程和工具的跨板块拼接；成长反馈中的排错、性能、认证、案例和贡献尚未形成闭环。

## 用户旅程(v2 重构 · 7 步生命周期 + 2 场景 tab)

> **重大重构(2026-06)**:把旧的「6 假阶段」(认知/选型/学习/获取/开发/支持——其实是几个**并行用法**,不是先后旅程,导致维度老错位)换成**开发者为一个真实目标走的 7 步生命周期**,并支持**两条场景线**(顶部 tab 切换)。

**7 步生命周期**(`STEPS`,id `L1..L7`):1 落地·找入口·选型 → 2 上手引导 → 3 配环境·拿 Toolkit → 4 动手写·查文档 → 5 编译跑通 → 6 调试·求助 → 7 进阶·跟生态(有经验后)。
- **两条场景**(`SCEN`,顶部 `#scenTabs` 切换 `setScen('op'|'train')`):**算子开发** / **训练**,**两条都已建**。切 tab 同时重渲染 旅程/热力图/楼层。
  - **训练场景**:`JOURNEY_TRAIN` + `STEP_MAP.train`,新增 3 个训练专属触点 **T2 训练 hub / T4 框架迁移 / T5 训练跑通·分布式**(其余步骤复用共享触点)。训练故事与算子**不同形**:情绪有**两个谷底**——L3 配环境(更重:CANN+框架+数据) + **L4 框架迁移**(NVIDIA 原生零迁移、昇腾需 torch_npu+MindSpeed)+ L5 分布式首跑门槛。**T2/T4/T5 的 NVIDIA 侧暂为文本 mockup(NeMo/原生框架/NCCL),待补真图**。
- **旧 24 触点全部保留、按 `STEP_MAP[scen]` 映射到 7 步**(深+广两级:步骤=粗、触点卡=细)。映射:L1{1.1,1.2,2.1,2.3,2.4} L2{2.2,3.2,3.3,5.4} L3{4.1,4.2,4.3,4.4} L4{3.1,3.4,5.1} L5{5.3} L6{6.1,6.2,6.3} L7{5.2,6.4}。
- **2 个贯穿能力**(`CROSS=['1.3','1.4']` 全站搜索/语言切换)不属某一步,单列"贯穿带"(热力图末尾 `.stagebar.cross` + 楼层 `#Lx`)。
- **客观重打分**:`RESCORE` 覆盖表(`TP.forEach` 应用)按真实路径同维度重锚、去 NVIDIA 偏向;均分 73.6/78.5 → **74.9/77.6**(gap −4.9→−2.7)。最大真实缺口收敛到 **step3 配环境**(−11);**step2 上手引导**昇腾微反超(算子 hub 5 环节框架 > NVIDIA CUDA 资源堆)。
- ⚠️ **进行中的内容 pass**:触点卡的散文结论(`c[]`/`rec`/`win`)+ 锚点要逐卡校订到"同维度 + 客观"。
  - **已校订**:`1.1 首页第一屏`、`1.2 顶部导航` 重锚到**昇腾开发者中心 `/developer`**(图 `08-ascend-developer.png`、SRC 改 `/developer`)对位 `developer.nvidia.com`——**不再拿品牌页 hiascend.com 比 NVIDIA 开发者页**(这是反复踩的锚点错位,见 memory `dev-portal-anchor-correction`);连带**综述①**从"动作导向 vs 品牌叙事"改成"一句话钩子 vs 卡片菜单(落地都不弱)+ 好落地页埋二级"。1.1 分 78/77。
  - **已校订(续)**:`2.1 产品总览` 把"昇腾品牌站矩阵 vs NVIDIA 开发者站 Platforms&Tools"明确成 **IA 差异本身**(单站 vs 双站)、并把"选型分诊"改成**共同可优化点**(不再单扣昇腾);`1.4 语言` SRC 改 `/developer`;综述 j2/j4/j5 的 plab "阶段X"→"步骤X"。
  - **审计结论**:其余卡(3.3/3.4/5.3/5.4/4.4 等)散文**已是"取舍"框架、昇腾长板有 surface**,不属偏向;`4.2 登录`/`4.3 Toolkit下载`的低分是**真实谷底**(登录前置+7步),非偏向,保留。`win` 维持 1.3/3.2/6.3(真实昇腾占优),1.1 现 78/77 但文案"落地都不弱"故不标 win。
  - **内容 pass 基本完成**;若用户仍觉某卡偏向,逐卡点名再调。
  - **NVIDIA 真图补齐(用户手动截)**:`06-nvidia-specs`(2.3 H100 规格页)、`07-nvidia-search`(1.3 全站搜索页;**据此把 1.3 从昇腾 win 改为平手 76/76**)、`08-nvidia-support`(6.2 Support 分层页)、`01-nvidia-brand-home`(nvidia.com 官网首页)、训练:`06-nvidia-nemo`/`07-nvidia-frameworks`/`08-nvidia-nccl`(T2/T4/T5 换真图,不再 mockup)。
  - **1.1 拆成两个先后触点**(用户:"先首页再开发者"):**`1.1` 官网首页**(hiascend.com ↔ nvidia.com,官网↔官网,76/74,讲单站vs双站)+ **`1.1b` 开发者门户首屏**(/developer ↔ developer.nvidia.com,开发者↔开发者,78/77)。两者都在 step1,STEP_MAP 两场景都加 `1.1b`。
  - **导航类触点用横条显示**:`.shot.bar`(aspect-auto + height-auto,满宽不裁),触点加 `bar:true`(现 1.2);否则 16:10 cover 会把导航长条裁得只剩中间。导航专图 `08-ascend-dev-nav`/`01-nvidia-nav`。
- **旧 6 阶段口径**(认知导航/产品选型/学习文档/资源获取/开发实践/支持社区)已废弃为"用法分类",仅在 git 历史可查。

## v3 四-tab 改版 + 用户视角触点(主体已落地,箭头待铺)

> **已落地**:① 顶部 4 一级 tab `showTab()`(概览/算子开发/训练/综述结论),内容分 3 面板(`#tab-overview` 封面+IA / `#tab-scenario` 旅程+热力+楼层,算子训练共用+`setScen` 驱动 / `#tab-synth` 综述+建议+责任);② 综述分三组(`JUDGES` 的 `g:'common'|'op'|'train'`,共性4/算子1/训练2,新 demo `demoMigrate`/`demoDist`);③ **每个触点带"用户视角"动线条**(`POV` map → `povOf()` → `.pov` 带:第一人称 say + 动线 chips,按场景变);④ **触点图按场景换图**(`pick()` + `aimg/nimg={op,train}`),导航 1.2 已接入标注图。
> **已完成**:**点击箭头铺满全部 28 触点、两侧都有**。机制:每触点 `aimg/nimg` 指向**烤进箭头的标注图**(`pick()` 按场景取),`bar:true` 让标注图整图显示(不 16:10 cover)。
> - **标注脚本**(`materials/.../screenshots/` 下用 `/tmp/annlib.py`):`annotate(src,out,anns,crop,pad,fsz)` = 裁区域 + **50% 透明圆点 marker** + 箭头 + 底部圆角标签条;`anns` 元素 `(tx,ty,label,color,lx)`,`tx=None` 则纯注记无 marker。**原图绝不改,标注版另存**(命名 `<图>-op/-train.png` 分场景 / `<图>-<id>.png` 通用)。
> - **颜色约定(铁律)**:`OP=#7c5cf0 紫`=算子专属点击 / `TR=#1f9fb8 青`=训练专属 / `NEU=#2f6fed 蓝`=两场景点同一处(蓝顺带表"这步两条线一样")。**箭头必须指到用户真会点的元素**(踩过:训练误指 NVIDIA「Training」,实为「Platforms and Tools」→NeMo)。
> - **分流(`aimg={op,train}`)的触点**:1.1b/1.2/2.1/3.1/3.2/5.1/5.2/6.1;训练专属 T2/T4/T5=青、5.3=紫(仅 op 出现);其余=蓝单图。
> - **昇腾侧箭头精确指元素**(能裁图定坐标);**NVIDIA 侧多为描述式注记**(反爬截不了可交互页,且部分是"页脚/无此页"的发现,如 Developers 在页脚、无集中 FAQ)。
> - **配套「用户视角」动线条**(`POV` map → `.pov` 带:第一人称 say + 点击动线 chips,按场景变):动线讲"路径"、箭头标"在这页点哪",互补。

下面是早期"计划"留档(方向不变):

- **顶部 4 个一级 tab**:**概览 / 算子开发 / 训练 / 综述结论**。
  - 概览 = 封面 + 全站 IA + 两场景总览(均分 / 算子单谷底 vs 训练双谷底 / 怎么读),**无触点二级**。
  - 算子开发 / 训练 = **二级 = 旅程总览 + 7 步**(每步点开是该步触点分析)。
  - 综述结论 = 综述(三部分,见下)+ 行动建议 + 责任归属,**无触点二级**。
- **触点按场景独立分析(核心)**:同一个页面,算子的人 vs 训练的人**点法/找的内容不同 → 分析不同**。不再共享一套散文。每个触点要带:**①用户动线条**(他怎么一步步点,场景配色 chips+箭头)+ **②第一人称一句话**("我是算子开发者,到这页要找 Ascend C…")+ **③每页截图上画点击箭头**。
- **点击箭头标注法(样板已出,待铺开)**:用 **PIL 把箭头+标签烤进图**(像素级、保证指准),不用 HTML 叠加(坐标更可控)。**算子=紫 `#7c5cf0` / 训练=青 `#1f9fb8`**;脚本见 git 历史(annotate():目标点 marker 圆 + 圆角标签框 + 箭头)。命名建议 `<img>-op/-train.png`。**铁律:箭头必须指到用户真会点的元素**——踩过 NVIDIA 训练误把箭头指到「Training」(实为 DLI 课程),正解是「Platforms and Tools」(→NeMo/框架)。样板:导航条 昇腾(算子→文档 / 训练→学习)、NVIDIA(算子→Docs / 训练→Platforms&Tools)。
- **综述分三部分(半成品)**:`JUDGES` 加 `g:'common'|'op'|'train'`(已给 j1/j2/j3 加 common,j5 待加、j4 改 op);**共性**=落地都不弱/配环境闸门/账号语言社区镜像/SEO 可发现性;**算子专属**=上手反转长板(算子 hub 5环节 vs CUDA 资源堆);**训练专属(待新增 2 条)**=框架迁移摩擦、分布式首跑门槛。综述 render 需按 g 分组加组标题(`#synthfloors` 渲染处,未改)。

## 可视化报告结构(`...-visual.html`,单文件)

`<style>`(token + 组件) → `<body>`(topbar + 楼层容器 + lightbox) → `<script>`(数据 + 渲染)。楼层顺序:封面 → **全站 IA 对照**(`#ia`) → **用户旅程图**(`#journey`:顶部 `#scenTabs` 场景 tab + `JOURNEY_OP`→`#jrnGrid`,六行网格 = 步骤头/触点/行为竖向流程图/情绪【昇腾红 vs NVIDIA绿双曲线】/痛点/机会点;render 参数化于 `JOURNEY.length`,7 列自适应) → **触点热力图**(`#heatmap`,`renderHeat` 按 7 步分组+均分+贯穿带,点行跳触点) → **7 步楼层**(`#floors`,`renderFloors` 按 `STEPS` 分组,每步 `#L{k}` + 贯穿楼层 `#Lx`,卡片走 `tpCardHtml(t)`) → **末尾综述**(5 判断各一层) → **行动建议**表 → **责任归属**楼层。
- **渲染函数化**:`renderJourney/renderHeat/renderFloors` 都是函数,`renderAll()` 一次性调;`setScen(id)` 切场景→重渲三处。`stepOf(id)`/`tpsOfStep(k)`/`stepAvg(k)`/`crossTps()` 为分组/聚合 helper。场景无 `STEP_MAP` 项(如 train)→ 三处各显"建设中"占位。
- **改触点分组**:只改 `STEP_MAP.op` 一行;**改分**:只改 `RESCORE` 一行(热力图/卡/旅程 meta/部门自动跟,旅程 meta 文字需手动对齐)。

### 触点卡结构(图文并茂,关键约定)

每卡 = 头(id + 双边评分药丸) + body 两列 + verdict。每列 = `who 标签 → 截图/mockup → 图下说明(adesc/ndesc)`;**图下紧跟一段"这张图里它怎么做"的文字**,不要图文分离。verdict = **差异分析**(完整句子 bullets,别写电报体) + **「昇腾该怎么做」rec**(独立高亮 callout,右挂「主责·部门」色标)。

### 数据与渲染(全在 `<script>` 内联,模拟+真实混合)

- `STAGES` / `TP`(24 触点:`{id,s,name,a,nv,aimg,atag,adesc,nm|nimg,ntag,ndesc,c:[[lab,txt]…],rec,win?}`)/ `JUDGES`(5 综述 + demo 类型)/ `ACTIONS`(P0–P3 表)。
- **`NV_REAL` 映射**:用户后补的 NVIDIA 真实整页截图 → 触点 id。渲染时 `nvimg=t.nimg||NV_REAL[t.id]`、`nvreal=...||!!NV_REAL[t.id]`;**再补 NVIDIA 真图只需在 `NV_REAL` 加一行**(文件丢进 screenshots/ + 加映射),无真图者自动落回 `nm` 描述的深色 mockup。
- **责任部门**:`DEPT_META`(6 部门:体验设计/资料/官网平台/产品/研发·工具链/社区运营,各带色)+ `DEPT_OF`(触点 id → 主责部门)。rec callout 与「责任归属」楼层都读它。**部门口径与 cann-dashboard 的「内部使用者」近似但不同**:这里多了「官网平台」(承接 登录/下载/URL/搜索),改归属只改 `DEPT_OF` 一行。
- 图表全自绘(纯 CSS + 内联 SVG,**无 ECharts**,离线可开):旅程柱/曲线、热力图、综述 Demo(hero/flow/matrix/path/discover)。
- **`SRC` 来源链接表**(`{id:[昇腾URL, NVIDIA URL]}`):每个触点 who 行的"真实截图"标签已换成**可点击来源链接**(`.srclink`,显示精简 URL),改触点锚点要同步改 `SRC` + 图。
- `heatColor(s)`:<66 红 / <72 金 / <78 蓝 / ≥78 绿(问题优先)。

## DJFI 评分内核(2026-06 · 名实相符化,已铺满 28 触点)

> **背景**:此前有过一次会话把分数改成"DJFI 摩擦指数"但**只立了方法论外壳、没接数据**(RESCORE 仍是手填值、封面均分写死、方法论楼层吹"公式可复现"却没有任何实测原料)。本次把**内核真正接上**。

- **引擎**(`<script>` 内,RESCORE 之后):`DJFI_ANCHORS`(16 指标 × best/worst/类型)+ `DJFI_DIM`(5 维度 A效率/B认知/C准入/D可执行/E可发现)+ `djfiNorm()` 归一化 + `djfiSide()` 合成(维度分=指标均值、触点分=维度均值,等权)。
- **实测表 `MVAL`**:`{触点id:{a:{指标:值}, nv:{...}}}`,**值由 AGENTS.md 取证 + 触点卡描述推定**(非凭空)。**缺测=该维度不适用此触点 → 排除出均值**(不填值)。**28 触点全部已铺**。
- **应用**:`TP.forEach` 里有 `MVAL[id]` 的触点,`t.a/t.nv` 由公式算出、覆盖 RESCORE,并存 `t.djfi={a,nv,m}`。RESCORE 现已被 MVAL 全量覆盖(留作 fallback)。
- **渲染**:① 触点卡底部 `djfiTableHtml(t)` = 可展开「DJFI 实测明细」(逐指标实测值→归一化分→维度分→触点分);② 方法论楼层 `#djfiRules`(锚点总表)+ `#djfiExample`(算例 4.3,**实时计算、不再手写**);③ 封面均分 `#coverAvg` 由 `updateCover()` 动态算(24 主触点等权)。三者在启动时 `renderDjfiRules();renderDjfiExample();updateCover();`。
- **归一化规则(铁律)**:数值 `(worst−实测)/(worst−best)×100`;摩擦布尔(登录/协议)有=0/无=100;能力布尔(代码可跑)有=100/无=0;比例 ×100。**改锚点只改 `DJFI_ANCHORS`、改实测只改 `MVAL`**,卡/算例/封面自动跟。
- **算完的结果(关键)**:封面 24 主均分 **77.2 / 83.5(gap −6.3)**——比旧手填的 −2.7 **更宽**,因为诚实计 friction 后 4.3 暴跌到 **21/87**(登录+协议+无内联可跑命令,C/D 维归零)。**昇腾新占优 5 个**(1.1 首页 / 2.3 规格 / 3.2 快速入门 / 5.2 模型库 / 6.3 FAQ,均已 `win:true`)。1.1b 翻成 NVIDIA 占优(80/92)、散文已据此改写。
- ⚠️ **铺满后散文与计算分可能冲突**:已校订 1.1b(认 NVIDIA)、2.3(认昇腾);其余卡若 `win`/"平手"措辞与算出的分明显矛盾,需逐卡再校。

## 社区承接 tab(2026-06 · 新维度,两侧 6 题全部铺满)

> **第 4 个一级 tab**`社区承接`(`showTab('comm')`,按钮 `data-t="comm"`,橙 `#e8833a`;`else` 分支自动接管显示 `#tab-comm`)。**与算子/训练 tab 同皮**:每条问题 = 一串「模拟真人找答案」步骤卡(昇腾左真图+注解 / NVIDIA 右),**优先官方、找到就停、找不到转第三方**;末尾给两侧综合承接分。

- **问题源**:算子开发人机协同时序图的 6 条问题(D 写kernel / M Tiling / X 内存越界 / O 注册集成 / L 精度排查 / 决策 soc版本),见 `community_uptake_questions.md`(自包含口径)。
- **打分=与 DJFI 同构**(实测→归一化→合成,**不是另一套**):每目的地实测 5 指标(②可抓取/③详尽/④版本清晰/⑤数量/⑥可信度,1–5)→ nm=v/5 → **综合=1−(1−OFF)(1−SEC)**(OFF=官方②×③、SEC=第三方⑤×⑥)× 版本因子`0.7+0.3·nm④`。官方文档/仓/论坛属官方、不计入第三方。第三方拆**六平台**(CSDN/博客园/知乎/华为云bbs/segmentfault/云厂商;知乎反爬403)。
- **对比**:每条问题配一条"换栈"的 CUDA 对照问,两侧各走一遍(NVIDIA 侧 docs.nvidia.com/forums/GitHub/StackOverflow)。
- **取证铁律**:绝不编造;真实检索(WebSearch+无头截图);区分实测/推断;受阻记中性「受阻」。**昇腾侧无头可截我自动跑;NVIDIA 侧反爬→给截图清单、用户手动补图**(命名 `comm-<Q>-nv-NN-*.png`,昇腾 `comm-<Q>-asc-NN-*.png`,标注版 `.ann.png`)。
- **6 题昇腾侧已铺满**(真图+注解+承接分):**D 77 / M 78 / X 70 / O 78 / L 77 / 决策 77**。承接分=能否找到可用答案(≠任务难易)。
  - **X 最低 70**:msSanitizer 小众、**第三方几乎只返回官方**(SEC 0.24)→ 没社区兜底,全靠官方,SPA 受阻代价最大。
  - **O 78 但任务摩擦最高**:torch_npu OpPlugin 要改源码+重编译(承接高≠上手易)。
  - **决策**:soc_version 靠 `npu-smi info` 易,但版本配套矩阵密集散乱、是高频踩坑。
  - 共性:官方深文档静态可抓+详尽,但①入口 SPA 挡 AI ②版本号严重散乱(④=2,版本因子 0.82 封顶)是全局拖累。
- **NVIDIA 侧已整合**(用户在真浏览器补完 15 张截图,我用 click-annotation skill 加箭头注解、按同口径打分填进右栏):**D 90 / M 96 / X 93 / O 90 / L 85 / 决策 96**。
  - **共性**:NVIDIA 官方文档**全部静态可抓 + 版本清晰**(无 SPA),SO 第三方普遍厚 → 6 题承接分全面高于昇腾。
  - **L 差距最小(85,昇腾 77)**:SO「numerical precision mismatch」该检索词命中 0(措辞偏窄·非真空,cuda-gdb 仍覆盖);昇腾 L 第三方反而厚(CSDN/华为云有量),拉近差距。
  - **X 差距最大(NVIDIA 93 vs 昇腾 70)**:compute-sanitizer + SO 7 条 vs msSanitizer 几乎无社区——昇腾这题最该改"官方直链可被 AI 抓"。
- ⚠️ **macOS 沙盒 MACL 坑**:在 Documents 下写新文件可能被加 `com.apple.macl` xattr,让 `xattr -c`/Chrome headless `file://` 都拒读;**绕道**:用 Python `open(...,'wb').write(b); os.replace(...)` 直接重写覆盖,新文件无 MACL 即解锁(`open` 命令不行、`/tmp/` 不在沙盒授权目录也访问不到)。
- ⚠️ **坑**:comm 面板默认 `hidden`,静态 `<img loading="lazy">` 在隐藏容器里点开 tab 不加载 → comm tab 的图**不要用 lazy**(已去掉)。

## 配色约定(品牌色)

- **昇腾 = 华为红 `#C7000B`,英伟达 = NVIDIA 绿 `#76B900`**(品牌色 + 评分语义统一用这两色)。改色时注意它们既是品牌色也是 good/bad 语义色,散落在 `:root` 变量、内联 hex、`heatColor` 字面量、JS gradient 里。
- 整体浅色通透 + 白卡柔阴影圆角(沿袭 cann-dashboard / IMG_3633 皮肤)。部门色另用紫/青/蓝/金/靛/粉,**不要**用红绿以免和品牌色混。

## 取证现状

**全部 24 个触点两侧均为真实截图,0 mockup**。NVIDIA 16 张(home/cuda-download/cuda-toolkit/industries/docs/quickstart/training/api/program/archive/samples/nsight/ngc/build/forum/blog),导航/搜索/语言/产品总览/规格/技术支持/FAQ 这 7 个导航级触点复用对应真页(`NV_REAL` 里映射)。昇腾 9 张主图 + 5 张「按重点裁」区段图(产品矩阵/Atlas规格/内联代码/开发工具/HiDevLab)+ 学习路径裁图。**注:解决方案/博客早期曾误用猜错 URL 的 404 截图,已更正为真实页 `/marketplace/solution`(可筛选方案市场)、`/developer/blog`(分类+热门排行),并据此把 2.4 72→76、6.4 68→72 上调,总均分 73.3→73.6。** 评分散见 `TP`(触点)、`STAGES`(阶段均分)、封面 metric;改分要同步这几处(热力图由 JS 自动重算)。

## 踩过的坑(重要)

- **NVIDIA 站点对无头浏览器强反爬**:`developer.nvidia.com`/`docs`/`forums`/`catalog.ngc`/`build` 等子页,headless Chrome 多半返回空白。NVIDIA 真图靠**人工在真浏览器整页截**(用户拖进 `~/Downloads` 后,因 macOS TCC 我读不了 Downloads,需用户在 Finder 拖进 `screenshots/`,我再按文件名标题对号改名)。
- **昇腾子页也会限流无头**:多次请求后 `hiascend.com` 子页(developer/blog、marketplace/solution 等)headless 返回空白;**绕过**:`--headless=new` + `--virtual-time-budget=14000~16000` + 等待 30~40s(`vh=2x` 更稳),换 IP/等一会儿也行。
- **别拿"猜错 URL 的 404"当证据**:踩过——把 `/blog`、`/zh/solution` 的 404 当短板证据,其实真页在 `/developer/blog`、`/marketplace/solution`。找不到先去 WebFetch 首页/搜索扒真实 href,别用 404 充数。
- **卡片缩略图只显示页面顶部**(`.shot{object-position:top}`):若文字讲的是页面中段模块(如学习路径、产品矩阵、内联代码),要用 `sips -c <h> <w> --cropOffset <Y> <X>` **裁出对应区段单独存图**,否则图文对不上。
- **class 命名别撞**:NVIDIA mockup 容器类是 `.mock`;标签曾误用 `class="tag mock"` → 被 `.mock{aspect-ratio:16/10}` 撑成大黄框。标签改用 `.tag.mk`。
- **页面很长(~2.8 万 px)**:无头截图验证要把 `--window-size` 高度开到 30000,再用 `sips` 裁带状区看局部。Chrome 偶发 exit 144 但文件已写出;多实例并发要各自 `--user-data-dir`。

## 查看与验证

```bash
open reports/ascend-vs-nvidia-2026-06-13-visual.html

# 无头整页截图(本报告纯 CSS/SVG,无需联网)
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ud=$(mktemp -d); "$CHROME" --headless --disable-gpu --no-sandbox --hide-scrollbars \
  --user-data-dir="$ud" --window-size=1180,30000 --virtual-time-budget=9000 \
  --screenshot=/tmp/r.png "file://$(pwd)/reports/ascend-vs-nvidia-2026-06-13-visual.html"
# 裁局部:sips -c <高> <宽> --cropOffset <Y> <X> /tmp/r.png --out /tmp/tile.png
```

## CHI 协同研究：两条既有基线（2026-08，勿重复当作参与者实验）

CHI 论文的协同研究不是从零再测“AI 可用性”或“开发者基础体验”。两者均已有独立研究和可复用的原始交付物；新的 20 人研究要观察的是**开发者在两条知识通道之间如何与 Agent 协同、核验、接管与回灌现场事实**。

- **AI 侧基线＝内容/知识对 Agent 的可用性**：源文件 `../opknow/20_human_ai_journey.html`。已按算子开发任务检验 Agent 如何从官方、第三方和模型自带知识中检索、读取、拼接并给出建议；其任务矩阵/时序图刻画“AI 面对什么知识供给条件”，不是让参与者扮演 AI 重新测一遍。
- **开发者侧基线＝官网/社区的基础体验**：源文件 `reports/ascend-vs-nvidia-2026-06-13-visual.html`。已按开发者从入口到跑通的旅程、触点和 DJFI 实测刻画人直接使用门户、文档、样例与社区的体验；不是在 CHI 现场重新做一遍完整 UX 评估。
- **CHI 新增层＝开发者—Agent 协同机制（DACT）**：真实项目回放 + 统一算子开发情境推演。应从上述两条已有基线选取具有代表性的任务/知识条件，记录参与者怎样直接读资料或借 Agent 获取资料、何时要求证据、补充本机事实、人工接管及设定验证 checkpoint。不得把新研究写成 CANN/CUDA 谁更好、真实上卡成功率或性能比较。早期讨论曾使用 DACM，现已废弃，正式名称为 **DACT = Developer–AI Collaboration Trajectory（开发者—AI 协同轨迹）**。

论文叙事：**AI 可用性基线刻画 Agent 的知识环境；开发者基础体验基线刻画人的知识环境；DACT 研究揭示两者并存且不一致时，人—Agent 分工如何被重塑。**

## 综合汇报 PPT(`reports/synthesis/index.html`)

由 **report-ppt-skill** 产出的单文件纵向翻页 deck(13 页),把**两个项目合成一份**:本项目(开发者侧 UX 体验旅程)⊕ `../opknow`(AI 侧「大模型对昇腾内容可获取性」)。主线:**Agent 时代,用户既包括开发者也包括 AI**。封面标题=**「业界大模型对昇腾社区内容可获取性分析」**。**只用算子开发场景**(已去训练)。

- **页序**:1 封面 / 2 AI趋势立论(cann#12 切角三卡,2026 数据)/ 3 人机时序图 / 4 两套度量 / 5 关键数字(胶囊)/ 6 人类旅程 / 7 AI可用性热力 / 8 竞品对照 / 9 撞点合一 / 10-11 黑底改进+A–F / 12 甘特 / 13 收尾。
- **🔴 头号铁律:能复用原件就别手搓——样式和内容都用原来的**(反复踩、用户多次打回)。不只是图片:**整块分析/结论(旅程、综述、行动建议、责任归属…)能从精调好的原报告(`reports/ascend-vs-nvidia-2026-06-13-visual.html`)直接搬/iframe 嵌进来,就别自己重画**——手搓的版本**内容更少、更丑**。原报告的楼层(`#journey/#synth/#actions/#dept` 等)是精调件,要用就**按内容适当分屏**(一层或一条综述判断一页),用 embedfix(同 seq-d3/arch-d3 套路:cp 原文件 + 注入脚本只露目标楼层、隐藏 topnav)iframe 进 deck 页;**别用 `var(--fs-*)` 自己拼组件**。判断顺序:① 原报告有现成的 → 嵌;② skill 有精调件 → 套;③ 都没有才手搓(且先提方案)。
- **铁律:能用源材料的精调原图就别手搓**(踩过坑两次——自画的 SVG/件很毛坯,用户两次打回)。已嵌入的真图(都在 `reports/synthesis/`):`journey-op.png`(本项目 7 步旅程图)/`ai-usability-heat.png`(opknow 17 可用性矩阵)/`touchpoint-heat.png`(本项目触点热力)。复用 skill 精调件:封面 s-cover / 胶囊 stat-grid / cann#12 三卡 .dh / 甘特 .rm / 黑底设计点 s-glow。**仍是手搓**:页4 .duo、页9 .collide(纯文字综述,源材料无对应图)。
- **页3 时序图 = 复用 opknow 20 的 D3 原图,不要截图也不要手搓**:做法=把 `opknow/20_human_ai_journey.html` 整页 `cp` 成 `reports/synthesis/seq-d3.html`,末尾注入一段 `<style>`+`<script>` 把 `.wrap` 里除 `.chartwrap`/`#tip`/`#tipmask` 外的子元素 `display:none`(隐藏标题/导航/Tab/滑块/结论),只露那张活的 D3 图——**hover 详情、交互全保留**;deck 第3页用 `<iframe src="seq-d3.html">` 内嵌。**横屏适配**:原图是竖长条,在 seq-d3.html 的 `renderV()` 里改两个常量——`dyV 54→38`(压行高)、`Wv 920→1180` + `LX` 生命线间距拉宽(`sec/off/ai/hu/tool` = 235/455/675/895/1110),使其接近横屏比例。场景默认 D(算子开发),训练场景 TR 数据仍在但 Tab 已随 `.wrap` 隐藏(只展示算子开发)。**布局=图文左右排**(左 flex:1 吃满高度、`.seq-side` 关联说明竖排在右 flex 28%)——别上下排,横屏 slide 上下空间挤。**透白卡套在「图」底下、不是套文字**:iframe 外包一层 deck 玻璃卡 `.card`,且 `seq-d3.html` 的 `html/body/.chartwrap` 背景改 `transparent`,让玻璃卡透出来(iframe `border:0;background:transparent`);右侧文字面板保持普通无卡。
- **页3「按关系讲解」高亮动效**(用户要的不是横向时间带、而是**竖向按生命线对**:讲矩阵评分=高亮 AI↔昇腾/第三方 的所有箭头、其余压暗;讲技术体验=高亮 人↔昇腾社区 的线)。在 `seq-d3.html` 里做:`renderV()` 给每条消息元素打 `data-pair`(`[frm,to].sort().join('-')`,如 `ai-off`/`ai-sec`/`hu-off`/`hu-sec`/`ai-hu`)、每条生命线打 `data-lane`(BRANCH 人独立分支线 pair=`hu-`+目标)。末尾 embedfix 脚本建右上控制条 `#seqctrl`(‹ / ▶按关系讲解 / ›)+ `applyHi()`:遍历 `#journey` 直接子元素——命中 `GROUPS[step].pairs` 的 `data-pair`→opacity 1、命中涉及 lane 的 `data-lane`→1、其余(决策/自身节点/阶段卡/无标记)→0.1~0.12;step 0=全亮(清 inline opacity)。`GROUPS`=[AI↔昇腾/第三方·矩阵评分, 人↔昇腾社区·技术体验](2 组),循环 0→1→2→0。重绘(滑块)后 renderV 回调 `__seqApplyHi()` 回填。**没绑方向键**(避免和 deck 翻页冲突),只点按钮;蒙层不挡 hover(改的是 opacity、不加遮罩,`pointer-events` 不变)。
- **深挖拆成「左图右内容」专页(用户最终要的形态)**:不是挤在一页右栏,而是**每个关系各拆几页,左侧统一是打着对应聚光灯的时序图、右侧是该页内容**。`seq-d3.html` 加 `?hi=N` 参数(`location.search` 读 → `go(N)` 锁定聚光灯 + 隐藏控制条),deck 各页 `<iframe src="seq-d3.html?hi=1/2">` 内嵌。左栏卡 **统一宽 `flex:0 0 52%`**(不一致会显得图大小不一)。**2026-06 从 36% 加宽到 52%**:36% 时图 SVG(1255×1182,近正方形)被缩到 ~0.35×、11px 字渲染成 ~4px 看不清(且左栏竖长、图下还空一片);52% 缩放升到 ~0.5×、字约大 1.5 倍可读,右栏(深挖页文字少 / 总览两张 `.ovm` 卡)仍放得下。改宽度只改 `index.html` 里 6 处 `flex:0 0 52%`(第3-8页左栏卡)。
  - **AI↔昇腾/第三方(hi=1)** 5 页:① 方法论+场景(怎么跑/7阶段26任务/算子涉及 D·M·X·O·L)② **AI 执行架构**(⚠**2026-06 顺序提到方法论之前**——时序总览→AI怎么跑→怎么测;⚠**此页改版**:`arch-d3` 当**主图(左 64% 卡)** + 右侧「如何运行 / 三种收场:①收敛 ②遇阻回路 ③凭记忆杜撰」文字面板,**去掉了原左侧 `seq-d3`**——因第3页已是整张时序图,架构页再放 seq-d3 会变「两张时序图」重复,用户打回。原描述:引 opknow 20 §4.3 的 Agent 循环图,**已重画**(详见下「当前状态」AI 执行架构图条):一次检索的内部流程——三来源(官方/第三方/自带)→④证据是否充分→充分则⑥收敛终答 / 不足则「能否继续检索」(未达上限且预期有效则换词回③再检索)→检索穷尽且无可靠证据时模型凭记忆杜撰。`arch-d3.html`=cp opknow 20 后注入 embedfix 只露 `#archView`、隐藏 tabs/代码、保留 `#tip`,**hover 详情可用**——与 seq-d3 同套裁法)③ **CUDA vs CANN 问题对**(5 个问句对,左 CUDA 绿/右 CANN 红,原文取自 opknow 18 §2)④ **指标怎么算的**(三源官方/第三方/自带 × 两关触达/质量 → 11 项 `.mxg` 网格 + ⑧成本/⑨⑩产出/⑪综合;**⑪=噪声-OR、一条渠道扛住就能答、受阻记0**,口径取自 opknow 18 §3/§4 `score_metrics.py`)⑤ **§9 重画矩阵**(算子 5 任务×6 维,**每格昇腾大字配色 / NVIDIA「N x」小字**,D 官方可抓=受阻红;数据从 opknow 17 `ROWS` 提取 cann/cuda 1–5 分)。
  - **人↔昇腾社区(hi=2)** 3 页:① 方法论(7阶段/24触点 + **7步 op7 可点击** `setHStep(k)` → 切下方 `step{1-7}-asc/nv.png` 真实触点截图 + 昇腾/NVIDIA 分 + 一句分析;14 张图从 `materials/.../screenshots` 各阶段代表触点拷来 `sips -Z 1000`)② **指标怎么定义**(DJFI 内核:5 维 A效率/B认知/C准入/D可执行/E可发现 × 16 指标 `.djg`,各带 best/worst 锚点,归一化 best→100/worst→0、维度=指标均值、触点=5维均值;数据取自 `ascend-vs-nvidia-2026-06-13-visual.html` `DJFI_ANCHORS/DJFI_DIM`)③ 触点评分卡(节选 6 触点)。
  - ⚠️ **zsh 数组是 1-indexed**:批量 cp 用 `${A[$i]}` 且 i 从 0 起会错位/丢首个,显式写命令别用数组下标。
  - **时序图左栏统一 52%**(用户:36% 太小看不清,大了清楚)——别再缩;**7 张** `flex:0 0 52%`(执行架构页 2026-06 改用 arch-d3 主图、不再有 seq-d3 左栏,故 8→7)。
  - **矩阵/分数一律重画、不截图**(用户明确:用 report-ppt-skill §9 模板重画,只取算子子集);截图仅用于「真实截图对比」证据(文档触点)。
- **第3页=纯总览**(已精简):36% 时序图(全亮、带控制条供现场按关系高亮演示)+ 右侧两张关系映射卡(`.ovm`:AI↔昇腾→矩阵 / 人↔昇腾→技术体验,各指向「后续 N 页」)。**所有时序图左栏统一 52%**(早先是 36%,因图缩太小字不可读已加宽,见上条)。早先的 postMessage 右栏联动(`__seqOnStep`/`.ss-pane`)已随精简移除,深挖内容全交给 hi=1/hi=2 专页。
- **图填满白卡 + 字够大(2026-06 重调)**:letterbox 留白是图比卡窄;`seq-d3.html` 调 `LX`/`Wv`/`dyV` 让图 aspect≈卡 aspect。**当前 `LX hu/ai/off/tool/sec=205/425/645/865/1085`、`Wv 1130`、`dyV 42`**(早先 Wv 1255 太宽 → 横向被卡宽压扁 → 字缩到 ~0.57× 看不清)。**外加所有图内 SVG 文字 `.attr("font-size",N)` 统一 ×1.35**(脚本 `re.sub(r'\.attr\("font-size",([0-9.]+)\)')` 乘 1.35 取半);marker 圆 r 13/16→15/18、`BARW/BARH 24/42→28/46`、`sideLabel` 偏移 22→28、wrapText 行高 11/12→14/16,配合放大的字不挤。改字号别只改一处——这套是「viewBox 收窄 + 字号整体放大」组合拳。
  - ⚠️ **放大后的错位重叠修复(2026-06,必读)**:1.35× 一刀切会撑爆几处密集区,**已分区回滚**:① **左侧两列(阶段卡 phW70 / 主导方带 owW44)的密集小标签回滚到原始字号**(axis dots 9 / count 10 / header 10 / phase名 9.5+wrapText lh11 / owner名 9.5+wrapText lh12)——它们是 skill 说的「局部小字例外」,不跟主时序区放大,否则横向溢出窄列、压到相邻列;② **blocked 返回标签 `✕抓取为空` + 用户独立分支标签回滚到 10.5**(密集二次注解,大字会横向交叠);③ **顶部 sD/sD2 三行错开**:blocked 返回 `ry=y+15`(贴紧 sD 下方)、非决策分支下沉 `+34`(沉到 sD→sD2 间隙),原先 +23/+26 时 b1 分支与 blocked 同高重叠;④ **图名 `.embed-title` 移左下(`bottom:8`)、控制条 `#seqctrl` 移右下(`bottom:8 right:12`)**——原先都在 `top` 压住顶部列头(图名压「阶段·人/AI」、控制条压「第三方社区」)。**口径**:主时序区(生命线名/节点 id/箭头流程标签)放大,密集注解区(左两列/blocked/branch)保持小——别再把它们一起 ×1.35。
- ⚠️ **单页截图脚本的坑**:`s[:first]+one+s[last:]` 会把**夹在 section 之间的内联 `<style>`**(`.op5/.qpx/.hm-*/.op7/.scard` 等都在那)一起删掉 → 截出来「没样式」是假象,不是 bug;验证时要把那些 `<style>` 块一并拼回(`re.findall(r'<style>\s*\.(lc-stages|op7).*?</style>')`)。
- **2026 AI 采用数据**(页2,Web 检索):JetBrains 2026.01 90% / Gartner 2026 Q1 80%企业嵌 AI Agent / 软件生命周期 2026 调研 97%组织。
- **网址带页码**:翻页回写 `#N`,打开 `index.html#N` 直接跳第 N 页(deck JS 已加 `replaceState`+加载读 hash;**同步进了 skill 模板** `deck-template.html`)。
- **截单页验证**:headless 不真滚动内层容器,截全 deck 只得首屏;**可靠法**=python 把 `#deck` 内容替换成只留目标 `<section>` 再 headless 截(`re.findall('<section class="slide.*?</section>'...)`)。
- **另产出 skill**:`~/.Codex/skills/click-annotation/`(把「截图上加点击注解」做成通用 skill,`annotate.py` 颜色/裁剪/场景全参数化,50% 透明圆点+箭头+底部标签条,原图绝不改)。
- **⚠ 当前状态(2026-06-24,覆盖上面若干旧描述)**:
  - **deck = 22 页(2026-06 拆页,含封面;开发者侧 iframe 嵌主报告见末条)**:**封面(双视角标题**:主标「昇腾社区可用性·双视角分析 / 开发者侧基础体验 × AI侧内容可用性」+ kicker/引语同步校平衡;原单写 AI 侧「内容可获取性」过窄) / **立论(head 01 为什么双视角)**=AI 采用三卡(90/80/97),底部 bridge 只留一句「但开发者真的信任 AI 给出的答案吗?」勾子 / **信任落差(head 02,新拆出独立页)**=把 **Stack Overflow 2025** 不信任数据(33%信任 / 46%不信任 / 66%被「看似正确、实则有误」误导)用**同款 `dh-card` 三卡**呈现(原先挤在立论页底 `.bridge.lite` 一行,用户要求单独成页;三卡 ic 用线性 SVG check/x/triangle,数据源全标 Stack Overflow 2025)。**整页红色警示主题**(section 加 `.warn` class scope):因内容=突出问题,改用 skill 状态红 `--g-red`(`#FF5A6E→#FF6F55`)系——**刻意避开品牌红 `#C7000B`**(那是昇腾色),`.warn` 覆盖 dh-num 渐变/dh-ic 红圈/dh-src 红字/accent 卡红渐变/dark 卡深红/bridge 浅红底;scope 在 `.warn` 不动立论页(#2)共用的 dh-card / 时序图总览(head 03) / **AI 侧 5 页**(**执行架构·方法论**·问法·指标·矩阵——架构在前:时序总览→AI 怎么跑→怎么测) / **开发者侧 11 页**(指标定义·方法·评分 + iframe 嵌主报告:旅程 / 5 条综述 / 行动建议 / 责任归属,见末条) / **结论 2 页**(见下条)。〔原 #12+ 的「两套度量/谷底/人类旅程/撞点/改进/A–F/甘特/收尾」早先删过,现按下条重新补了结论。〕
  - **AI 执行架构图(`arch-d3.html`,AI 侧第 2 页)= 重画 + 「按环节讲解」动效**:重画补 **⑦模型自带知识**第三来源(与矩阵三来源对齐)、写明继续检索/停搜/**凭记忆杜撰**的触发条件、`web_search` 标「官方+第三方一并返回」、终答改中性色、删「老实做法」改「模型无法识别自身不知道→凭记忆杜撰」;右上 `‹▶›` 控制条 **7 拍逐环节聚光**(高亮当前节点 / 其余压暗),末拍点出「无可靠证据→凭记忆杜撰」风险。⚠ **讲解动效驱动 deck 外层说明、不是 iframe 内**:arch-d3 每拍 `postMessage({__archCap})` 给父页,`index.html` 监听后更新右卡 `.cmp-cap`——原先更新的是 iframe 内被 embedfix 裁掉的说明行,故看不到变化(踩过的坑)。
  - **AI 侧指标页(「指标如何计算」)**:①②③④ 拆成**一指标一格**、每格悬浮弹出 `score_N` 打分档(取自 opknow 18 §3);补 ⑧⑨⑩(过程/产出);⑪综合重写为 K×版本因子×成本因子、标明 OFF/SEC/OWN 三源构成。
  - **开发者侧页序 = 指标定义 → 方法论 → 评分**(指标即评分标准,排在「右侧已带得分」的方法论/评分前面)。
  - **翻页 = cut 瞬切**(slide `position:fixed` 堆叠 + `.active` 切换,去 scroll-snap;键盘/滚轮/触摸/`#N`/概览/全屏都在;**不是** fade,用户最后选了 cut)。
  - **矩阵(页8)= 重建 + 逐格核对**:布局 = 第1列「检索问题」(`1-5` 阿拉伯编号 + 任务名,`grid-row:span 2` 跨两行,**编号徽章按综合分状态配色** 红<.60/金<.70/绿)+ 第2列 `CANN`/`CUDA` 栈标签 + 6 维等大格;**数据按 opknow `ROWS` 逐格核对**(曾把 D 的「受阻」错放「官方可抓」列——其实在「正文详尽」、D 官方可抓=2);**综合分两侧都必须用 opknow `confCompute()` 公式复算具体小数**(如 D CUDA .88、M .94、X .88、O .84、L .84),不要再写笼统「高」;`d(v)` 把 1-5→[display,score×20],受阻→[受阻,0]。
  - **矩阵后新增全量矩阵页(2026-06-30,2026-07-01 调整)**:算子子集矩阵后加一页 `opknow 全量矩阵`,展示 26 个任务 × 11 指标,每任务 CUDA/CANN 两行,综合列同样用 `confCompute()` 小数(`1.00` 保留完整格式)。这页是全局分布图,不要展开逐格解释;细讲仍用前一页 5 个算子问题子集。**矩阵色阶固定为 2 红 / 3 橙 / 4 绿 / 5 蓝**,综合小数也按同一档位映射;不要只给综合列做层次。全量矩阵任务列要宽、栈列要窄,任务名尽量不换行;**场景放在任务左侧独立纵列**(选型转换/算子开发/训练迁移/环境容器/算子排障/训练排障/推理部署/性能优化/调试迁移),不要再用穿插分组行;指标表头是两层:官方触达 / 官方质量 / 生态支撑 / 成本与产出 → 具体指标。术语一律用**第三方**,不要使用旧称。
  - **任务编号 = 阿拉伯数字 1-5**(矩阵/op5/问题对 `.ql`/时序图「检索X·矩阵X」全统一);⚠ **内部 `data-letter`/节点 id 仍是 D/M/X/O/L 不动**(左右联动靠它),改显示别碰内部。问题对页结构现为 `.qtask`(并发对话改过),联动 `data-letter` 直接写死在 `.qtask` 上(别用读 `.ql` 文字的旧 tagger,已删)。
  - **时序图交互全套(`seq-d3.html`)**:① **两级聚光**——聚光态下悬浮**组内**某条线 → 它全亮、同组其他线 0.32 次要黯淡、非组 0.1;**只响应当前组内的线**。② **模态点击钉住**——点组内线钉住聚焦(再点取消/点别条切换),点空白或线外任意处取消(click 挂 `document`);`curFocus()=hoverMsg||pinnedMsg`,`go()` 切关系时重置。③ 每条线叠 **18px 透明热区线 + `cursor:pointer`**(细 SVG 线热区只有线宽、点不到,只有线上文字能点 → 加宽)。④ **左↔右联动**:`notifyHover()` postMessage `{__seqHover:curFocus()}`,父页按 `e.source` 定位 iframe→section;矩阵/问题页按 msg 里字母 D/M/X/O/L 压暗非匹配 `[data-letter]`;**开发者方法论页**(`#hstep0` 判定)按 **分支/决策 id→7阶段** 映射 `{b0:0,b1:3,bSoc:2,dSoc:2,b2:2,dVer:2,bTil:3,dTil:3,bAcc:5,dAcc:5}` 调 `setHStep`(⚠ Gitee 那条分支 id 是 `b2` 不是 `bVer`;决策块 dSoc/dVer/dTil/dAcc 也要入表)。⑤ 生命线高亮加粗变色(`data-col` 存色);第三方社区即使在组也半透(次要部分)。⑥ 两图左上角灰色图名(embedfix 注入 `.embed-title`)。⑦ **决策点(黄菱形)标题放菱形左上方**(`renderV` 里 `kind==="decision"` 的 `d.t` 标签 `text-anchor:"end"、x:-20`——用户嫌右边被箭头挤不好看;原作者本怕压「主导方」列才放右,实测放左可读)。⚠ **`seq-d3.html` 已和源 `../opknow/20_human_ai_journey.html` 大幅分叉**(生命线顺序重排、术语改名 第三方→第三方平台/官方→社区、决策标签左置、embedfix)——**别再当干净 cp,re-cp 会丢这些手改**;改时序图直接改 `seq-d3.html`。
  - **全屏时序图页 + 放大查看(2026-06-30)**:用户选方案 B,在原第 4 页(AI 执行架构)前新增一页 **`04/ 时序图 · 全屏`**,只放 `seq-d3.html?full=1` 的全屏时序图,让投影时先看完整关系。`seq-d3.html` 通过 `IS_FULL_SEQ` 判断 `?full=1`:只在 full 模式拉宽生命线间距(`Wv=1440`)、略增行距、主时序文字 `seqFont()` 放大;普通嵌入版保持原尺寸。`index.html` 给所有 `seq-d3.html` iframe 所在卡片自动加右上角 `.seq-zoom-btn`,点击打开 `.seq-modal` 全屏弹层,原有 `?hi=1/2` 会保留并追加 `full=1`。从新增全屏页翻到后面的 AI 执行架构页时,`triggerSeqMagic()` 会创建 `.magic-seq-ghost` 临时 iframe,按源图区域 → 下一页左图卡(`data-magic-target`)做 0.72s 缩放移动,模拟 Keynote Magic Move。⚠ 本地验证若用无头 Chrome/浏览器插件访问 `file://` 可能被系统策略拒绝,至少要做内联脚本语法抽取检查 + 页码/DOM 结构检查。
  - **🔴 对标术语铁律(用户反复强调)**:**CUDA ↔ CANN(技术栈对栈)、英伟达 ↔ 昇腾(品牌对品牌)**——**严禁「CUDA vs 昇腾」这种栈对品牌的错配**。AI 侧(矩阵/问法/方法论/指标)统一写成 **NVIDIA 侧「CUDA / 英伟达」 vs 昇腾侧「CANN / 昇腾」**(组合式,栈+品牌一起);开发者侧(基础体验)比品牌时用 **昇腾 vs NVIDIA**。已修 #6/#7 标题、#6 bridge、#7 问法两栏、#8 理论依据卡里的错配。新写文案务必照此对标。
  - **⚠ 协作坑**:`index.html` 被**多个对话并发改过**(问题页 `.qpx`→`.qtask`、左栏宽 36%↔52% 都是别处改的)→ 两边同时改会打架,**同一时间只在一个对话改**;每次动手前先读最新文件,**用 python 按内容匹配替换、别按行号**(行号会因并发改动错位)。
  - **全篇去口语化(铁律,反复踩)**:deck / seq-d3 / arch-d3 含**图内 SVG 文字**一律书面语,不许口语(见 memory `no-colloquial-wording`)。已踩词→书面:有据就靠谱→证据充分时可靠;一把捞回→一次检索即返回;搜不动/搜不到→检索已穷尽/检索无果;看着对其实错→看似正确、实则有误;编/硬编→杜撰/凭记忆杜撰;模型没有「我不知道」的开关→模型无法可靠识别自身不确定性。**2026-06 又一轮全局扫(25 处)**:拍脑袋→主观臆定;干完→完成;派去查资料→受其委托查阅;找知识→获取知识;逛官网→浏览官网;怎么读→读法;来回→往返;找不到就换个方向→检索受阻则转换方向;真会一个个去查→逐项检索;带着问题去检索→携问题检索;各做一遍/各问一遍→各实测一遍/各提问一遍;三种收场(够了/不够/不知道)→三种结局(证据充分/不足/缺失);全断才崩→全部受阻则失败;瞎逛→无目的检索;最劝退→最易致流失;自助不错→自助尚可。**⚠ 别用辩解式开头**「不是 X」「并非 Y」——用户:有事说事、直接陈述结论(「本指标体系并非主观臆定:…」→「每一维指标都对应成熟…理论」)。
  - **页标题=「像人说的话」但仍书面(2026-06,用户点名 #8)**:**去口语 ≠ 堆术语**——标题既不能口语,也不能写成给工程师看的密文。**禁**:`score_N()`、`SPA`、`kernel`、`×`/`→`/`≠`(箭头乘号当连接符)、`best/worst 归一化`、`三源×两关→11项` 这种符号化/电报体;**要**:一句话讲清这页给观众看什么,结论导向 + 书面词(检索/证据/维度,不用 搜/编)。已改 10 个标题(#5–#14),例:`指标如何计算:三源×两关→11项,score_N()`→`AI 有没有用上昇腾知识,从哪些方面打分:从「能不能找到」到「找到的够不够用」,共 11 项`;`矩阵评分:写 kernel 官方正文 SPA 抓取为空…`→`打分结果:「写算子」这一关最低——官方 how-to 正文不可取回;其余卡在版本散乱、第三方资料少、模型自带知识弱`。改标题先自查有没有观众看不懂的符号/缩写/内部变量名。
  - **次级 UI 低饱和(memory `muted-secondary-ui`)**:序号徽标 / 说明横条别用高饱和实心紫,改中性灰或淡透明——如问题对 `.ql` 数字徽标(中性灰底)、第2页底部 bridge(浅紫透明底+黑字,宽度对齐上方三卡)。
  - **右上角序号全连续 01–13**(2026-06 拆「信任落差」后从 01–12 顺延为 01–13):封面外 13 页顺序编号(立论 01 / 信任落差 02 / 时序图 03 / AI 侧 04–08 / 开发者侧 09–11 / 结论 12–13);**三张支撑页(执行架构 05 / AI指标定义 07 / 基础体验指标定义 09)也编入**(原先跳号、缺 03 已修);改序号只改各页 `head-r` 文本。「指标口径」已改称「指标定义」。**head 左上(2026-06 同步 pptskill 更新)**:`.head-l` 用 `flex-direction:column-reverse` 让 `.subttl` 显示在大标题**上方**,且 `.subttl` 改用**章节名**(4 章:立论 / AI 侧 · 内容可用性 / 开发者侧 · 基础体验 / 结论)——同章多页共用一个 eyebrow;来源标注(opknow / ascend)仍在 head-r 第二行。
  - **🔴 开发者侧扩展 8 页 = iframe 嵌主报告精调楼层(2026-06,重做)**:用户嫌开发者侧方法页太简单,要把 `reports/ascend-vs-nvidia-2026-06-13-visual.html` 的「一步步分析 + 结论」搬进来。**第一版我手搓重画(`.jr-/.syn/.acts/.dp`)被打回——内容少、丑**;改成**直接 iframe 嵌原报告楼层**(头号铁律「能复用就别手搓」,见前面)。做法:`reports/synthesis/ar-embed.html` = `cp` 主报告 + 注入 `#embedfix`(读 `?sec=ID`:加 `.embed` class 隐 topnav/netbg/toc/lb/`.footer`;`display:none` 所有 `.floor`、只露目标楼层;**沿祖先链 `removeAttribute('hidden')`+清 display:none**——因 journey 在 `#tab-scenario`、synth/actions/dept 在「综述结论」tab 面板里默认 hidden;synth judge 还要隐同层其它 judge 与 group 头;隐目标 `:scope>.floor-hd`(deck 头已给标题);`setInterval` 重试因 synth/journey 是 JS 异步渲染)。deck 在「触点评分(11)」后插 **8 个 iframe 页**(每页 `.body-area` 里一个 `<iframe src="ar-embed.html?sec=...">`):**12 旅程**(`?sec=journey` 原报告 7 步旅程图,触点×情绪×痛点/机会一应俱全)/ **13–17 五条综述结论**(`?sec=j1..j5`,各一页带原 DEMO:j1 落地钩子·j2 下载闸门−66最高杠杆·j3 账号语言镜像·j4 上手反转长板·j5 被全球搜到SEO;训练 jt1/jt2 略)/ **18 行动建议**(`?sec=actions` P0–P3 表)/ **19 责任归属**(`?sec=dept` 6 部门)。⚠ 改主报告内容后 **ar-embed.html 要重新 `cp`+注入**(它是副本)。 ⚠ **re-cp 后必改 `const IMG`**:从 `../materials/…` 改成 `../../materials/ascend-vs-nvidia/screenshots/`——ar-embed 在 `reports/synthesis/` 比主报告(`reports/`)深一级,不改触点截图全 404 挂掉(踩过)。⚠ **别再手搓这些**——原楼层是精调件。
  - **🔴 单触点页 25 页 = `ar-embed.html?tp=ID`(2026-06-30 改为证据页,2026-07-01 压缩顶部)**:用户反馈 #33–57 字太多、图太小后,单触点页改成**证据页**:顶部一行两卡=「算子开发者视角」+「摩擦指数」;中间 **昇腾 / NVIDIA 两张大图并列**;底部只保留 1–2 条简短差异分析。**不再显示「昇腾该怎么做」**,行动建议交给后面的结论行动页统一讲。实现口径:`.tpsolo` 三行网格 `auto 1fr minmax(54px,auto)`,右侧 summary 固定窄列约 `164px`,只装「昇腾分 / NVIDIA 分」,给左侧 `.pov-say` 与 `.pov-flow` 留空间;`.tpleft{display:contents}` 让 `.djfi` 和 `.tpcard-body` 进入主网格;`.shotcap` 隐藏;`.concl li:nth-child(n+3)` 隐藏;`.rec{display:none}`。顶部 `.pov-say` 与 `.pov-flow` 同行,summary **不显示 `dj-badge` 和“点击展开明细”**。底部 `.verdict` 改 `overflow:auto`,正文超两行时可滚动,不能硬裁掉。
  - **AI 侧问题/发力点 8 页(2026-06-30,矩阵后)**:把 `../opknow/19_findings_ux_synthesis.html` 的「七个问题 / 内容可用性结论」搬进来。**①七个问题(§1)= 纯文本丑、用户要求重排**:手搓 `.pg7`(4×2 网格,7 问题卡 + 1 深色收口格,①② 标红「结构性」)。**②内容可用性结论 §3 八卡 = iframe 嵌原卡但做投影精简**:`reports/synthesis/ux19-embed.html?card=N` 隐卡内 `h3`。**⚠ `N` 是 §3 卡片在 DOM 里的序号、不是建议编号**(现行 1 版本 / 2 检索直达 / 3 错误码 / 4 how-to / 5 llms / 6 页面结构 / 7 第三方 / 8 专题 / 9 语料);改 §3 卡顺序或新增卡后必须同步 deck 的 `?card=`——2026-12 已修过一次「结论 2–8 页配图整体错位一格」,左侧只保留前两条重点 + why,隐藏长的 `.nvref`,右侧 demo 放大。⚠ 有 demo/精调的仍嵌,但汇报页要少字、书面、重点明确。
    - **2026-06 改版(用户反馈)**:**只留内容可用性结论 8 页、去掉使用侧 7 页**(`card=9–15` 的 deck section 删掉);embedfix 升级:**去掉 `.uxcard` 白底盒子**(`background/border/box-shadow/padding` 全清,直接铺 deck 灰底)+ **有 demo 的卡 JS 重排成左右**(`.ux-left` 文字 37% / `.ux-right` demo,`.demotitle` 处切分,避免竖向堆叠被截断),纯文字卡(4–8)全宽居中。⚠ **坑**:给目标卡的 display 规则**必须 scope 到 `.ux-show` 类**(JS 给目标加),**别用广谱 `.uxcard{display:flex!important}`**——`!important` 会顶掉 JS 给其它卡设的 `display:none`,导致 `card=4` 冒出 `card=1`(踩过)。
  - ⚠ **插页后 corner 页码用脚本统一重排**:deck 中段插了 16 页,后面所有 `head-r` 前导号全变;用 `re.sub(r'(<div class="head-r">)\s*\d+\s*( ?/)', ...)` 按文档顺序重编 01..NN(**现 deck = 35 页**:封面 + 01–34;中途删过使用侧 7 页、指标从 1 页扩成 5 页,**页数常变、以 `grep -c '<section class="slide"'` 实际为准**)。
  - ⚠🔴 **旅程页(#27/#29)宽度与裁剪处理(2026-07-01 修正)**:① 非 tponly 的 `?sec=` 嵌入沿用主报告 `.wrap{max-width:1180px;margin:0 auto}`——文字类楼层(j1–j5/actions/dept)保持限宽利于阅读,但 journey(7 列 grid)必须 `body.embed.sec-journey .wrap{max-width:none}` 解开限宽;② 之前为保宽排除了 journey 缩放,在当前 deck 右栏高度下会造成上下裁剪;现做法是**先压缩 journey 内部垂直节奏**(`jrn-*` 行高/内边距/情绪区高度),再允许 `fit()` 按高度轻缩,这样不牺牲横向宽度也不裁顶/裁底;③ deck 左侧说明栏保持 `flex:0 0 17%` 让 grid 更宽。**记住:嵌入楼层"变小/变窄/被裁"先查 `fit`/`scale` 与 `.sec-journey` 局部样式。**
  - **杂项 UI(2026-06-28)**:① **摩擦明细浮层**=`<details>` **点击**开合(`summary{cursor:pointer}`)+ `.djfi[open] .dj-pop{position:absolute;top:100%}` 浮层——浮在内容上、不挤压布局、不触发 `fit` 缩放(别做成 hover-only、别去掉点击,用户要点击展开)。② **#10–15 指标卡 `.mcard`**:去 `border-left` 左描边、改透白玻璃卡(对齐 `.card` 公式)。③ **#17 七个问题卡**:每张右上角加**淡水印 Lucide 线性图标**(`.p7-ic`,`opacity:.06`、`z-index:0` 压文字下层,`.p7>*{z-index:1}`)做配图,缓解纯文字。④ **总览页(按 O)悬浮出页码**:`#deck{counter-reset:slideno}`+`.slide{counter-increment:slideno}`+`.slide:hover::after{content:counter(slideno)}`。
  - ⚠ **iframe embed / 滚动 通用坑(都已修)**:① **嵌入页布局**——opknow18/19 的 `body` 有 `padding-left:188px`(原固定 TOC 侧栏留位),embedfix 只改 `.wrap` 不够,**必须 `body.embed{padding:0!important}`**,否则内容整体被推到右下、不居中;再 `body.embed{display:flex;justify-content:center}` 或卡 `height:100vh` 做竖直居中。② **鼠标在 iframe 上滚不动页**——deck 靠 `wheel` 事件翻页,但 wheel 被 iframe 吃掉不冒泡;解法:每个 embed(seq-d3/arch-d3/ar-embed/ux19-embed/m18-embed)末尾加 `<script id="deckwheelfwd">` 把 wheel `postMessage({__deckWheel:deltaY})` 给父页,父页 `deckWheelNav()` 复用 `wheelLock`+next/prev 翻页。新增 embed 记得带这段转发。③ **总览页(按 O)滚不动**——deck 用 cut 瞬切、base `body{overflow:hidden}`,总览模式没放开纵向滚动,页多了缩略图滚不到底;`body.overview{overflow-y:auto;overflow-x:hidden}` 即解(对齐更新版 skill 模板的 `body{overflow:hidden auto}`)。
  - **🔴 加载优化(2026-06-28,用户嫌慢 + 先闪原始页)**:两件事。① **iframe 懒加载**:deck 有 **60 个 iframe**,一次性并发加载极慢;把 `index.html` 里所有 `<iframe src=...>` 改成 `data-src`,加 `lazyFrames(center)`(只给当前页及相邻 ±1 的 `iframe[data-src]` 注入 `src` 后 `removeAttribute('data-src')`),在 `updateCurrent(idx)` 里调用(初始化 `updateCurrent(start)` 也会触发)。相邻预载→顺序翻页时下一页已就绪。⚠ 总览模式未访问过的页 iframe 是空白(但 deck 标题在外层、够导航);新增 iframe 记得用 `data-src`。② **no-flash(先隐藏再淡入)**:embedfix 跑在 `setInterval` 里,所以原始报告先整页渲染、几百 ms 后才被裁剪——中间闪原始页。**每个 embed(ar-embed/ux19-embed/m18-embed/seq-d3/arch-d3)`<head>` 末尾**加 `<style>html.embed-wait body{opacity:0}body{transition:opacity .14s}</style>` + 一段把 `embed-wait` 类**同步**加到 `<html>`(body 绘制前)的 `<script>`(带嵌参的报告类条件加;seq/arch 这种纯嵌入文件无条件加),并在各自 embedfix **首次成功**处 `document.documentElement.classList.remove('embed-wait')` 揭显 + `setTimeout(reveal,3000)` 兜底。轮询顺带从 80/90ms 提到 30/40ms、加 `DOMContentLoaded` 即试一次,揭显更快。⚠ 揭显**必须**挂在 embedfix 成功点,只靠 3s 兜底会黑屏 3 秒(比闪烁更糟)。
  - **AI 指标定义重做成 5 页(2026-06,替换原 #8 seq-d3+mxg)**:用户要去掉时序图、放 `../opknow/18_metric_definition.html` 的 §s3(指标怎么形成)+ §s4(逐项定义),并加一页「理论权威依据」防质疑。① **理论依据**(自写 `.auth` 6 卡:对照实验 / 信息觅食价值链 / findability·retrievability / parametric knowledge / noisy-OR / score_metrics 可复现)——只引真实可核查经典文献/论文;标题直接陈述结论。② **§s3 怎么形成**(iframe `m18-embed.html?sec=s3`)③④⑤ **§s4 逐项定义按组拆 3 页**。**2026-06-30 标签/配色修正**:页 #9/`m18-embed.html?sec=s3` 及后续指标卡统一遵循 `report-ppt-skill` 灰底规范。**Codex 正式 skill 注册**:`report-ppt-skill` 已从 `/Users/hsin/.claude/skills/report-ppt-skill` 复制到 `/Users/hsin/.codex/skills/report-ppt-skill`,后续新会话应按正式 Codex skill 触发;本项目仍可直接读该 skill 的 `references/type-and-color.md`/`checklist.md`。
  - **结论 2 页(20 核心结论 + 21 设计点链路,2026-06 新增)**:用户要「突出之前做的 5 个设计点,且体现 **分析→结论→设计点** 的链路」。① **20 核心结论**=3 张 `.cc` 卡(AI侧/开发者侧/合),各带证据 chips(矩阵.41 / 架构图杜撰 / 配环境−11 / Toolkit−66 / 上手L2反超…)。② **21 设计点·链路**=`.chain` 网格,每行 [号+人/AI 徽标] + 三栏 **分析依据 → 结论 → 设计点**(设计点格 AI 紫 / 人 蓝)。5 个设计点:①智能助手把碎片化信息总结为场景化结构化答案 ②文档=即取即用/可对话/可运行的智能触点 ③沉浸交互式学习 ④基于意图的学习路径推荐 ⑤社区知识 skill 化复用给外部大模型(=①②④对 AI 侧的收口)。归属:①②⑤=AI侧分析推出、③④=开发者侧旅程推出。证据全部锚回 deck 前面页,不是凭空列设计点。⚠ **字号走 ramp 上档**:结论卡标题 `--fs-h2`、正文 `--fs-body`、链路格 `--fs-body`、徽标 ~30px,`.ccg`/cell 用 `flex:1` 撑满竖向空白——**别用 xs/sm 那两档**(初版用低了、字太小、页面留白多,已上调)。
  - **术语口径(2026-06-30)**:面向观众的综合汇报里尽量不用 `SDK`,统一改为 **Toolkit**(如「Toolkit 下载」「配环境·拿 Toolkit」);泛指移动侧时写「移动端开发包」,避免生硬的「移动 Toolkit」。
  - **结论行动页 tab / rgoal(2026-06-30)**:顶部板块 tab 已移到右上角 `.head-r.board-tabs`,替代原来的「行动页/板块」小字;只保留 tab,不放「负责的板块」说明。点击跳转靠 `.bk-strip[data-group="exp|doc|dev"]` 分组,不要再依赖说明文案。`div.rgoal` 右下角语义图标按 `data-board` 的 `1.1/1.2/.../3.2` 前缀匹配,别用旧 `01/02` 前缀,否则 mask 失效会露成方块。图标用 Lucide 风格的简洁线性路径,不要手写复杂交叉图标,水印放大后线条穿插会很明显。`rgoal` 左栏保持 30% 宽,不要为解决换行加宽挤压右侧。⚠ `rgoal` 是 flex column,正文必须包在 `.rgoal-t` 里;否则裸文本和 `<b>` 会各自成为 flex item,导致加粗词独占一整行。重点短语仍用黑色加粗 + 轻底色,`b` 保持普通 inline,不要做成 tag/inline-block/nowrap。
  - **基础体验结论页 #60–64(2026-07-01)**:外层标题和 `JUDGES` 文案都改成更短、更结论导向的说法。嵌入页样式用 report-ppt-skill 的「黑卡主结论 + 对比点列」:`.lead` 是黑底主结论卡,下面每段做带圆点的对比说明,不要再做一排浅色证据卡;加粗词用黑色加粗 + 衬色底,黑卡内加粗用白字衬色。不要再写大段解释;每页只突出一个主结论。#65 三角色总览颜色必须和后续角色页对应:体验设计=紫 `#5b5bd6`,资料内容=青 `#1788a8`,开发=蓝 `#2f6fed`;每张卡先放黑色 `.cc-focus` 重点条,再放职责与指标,避免文字平均用力。
  - **全 deck 字号对齐更新版 skill ramp(2026-06)**:`:root` 的 `--fs-body` 升到 `clamp(13.5px,1vw,16px)`、`--fs-h3` 升到 `clamp(14px,1.05vw,17px)`(其余档不变),与 `report-ppt-skill/references/type-and-color.md` 的新 ramp 同步。并把全 deck **约 40 处硬编码 `font-size:Npx` 收敛到 ramp token**(`≤11px→var(--fs-xs)`、`12px→var(--fs-sm)`),只保留 13/14/15/16/18px 的 bespoke(封面 `cv-*`、统计大数 `stat-num`、链路序号徽标 `.ch-b .bn`)。**以后新增文字只引用 `var(--fs-*)`、别再手写 px**(skill 铁律);`grep 'font-size:[0-9]' index.html` 自查欠账。
  - **⚠ 放大字号必分两类(用户反复强调)**:① **「写在材料上的字」**(直接铺在页面底上的内容/标签:阶段条 `.lc-stages`、任务卡 `.op5-i b/small`、开发者侧 7 步 `.op7-i b`、触点分析 `.hs-ana`、问题对内容 `.qx-intent/.qx-c`、结论卡正文…)→ **该放大**(普遍 xs/sm→sm/body)。② **「组件/图表里的字」**(受组件尺寸约束:**矩阵 `.hm-*`**、DJFI 网格 `.djg`、指标网格 `.mxg`、时序图/架构图 iframe 内部 SVG、各种徽章/页码/轴标签)→ **不动**,放大就挤破/溢出。**「整体调大」≠ 全局 ramp×N**——要逐类区分,只放大第①类。(把硬编码 px 收敛到 xs 不会变大,因为 xs=9–11≈原值;真要大必须升一档到 sm/body。)**已按 skill「角色→档位」映射系统性过一遍**(正文/说明/场景→body):副标题 `.subttl`、信任落差三卡正文 `.dh-d`、总览映射卡 `.ovm-d`、指标页总结句 `.mxline` 等全升到 `--fs-body`;`.seq-note` xs→sm。**别再点哪改哪——新增页直接照角色映射给档**。
  - **第5页「问题对」**:每任务补「**同一意图**」横幅(取自 opknow 18 §2)+ 名称/意图/两问装进**半透明白卡 `.qtask`**(无描边);并去掉「CUDA 不放水、昇腾不刁难」。
  - **⚠ 收尾铁律(本人反复忘)**:每轮改完**必须**同步本文件 + commit + push,不要攒到最后;用户多次因没更新 AGENTS.md 而不满。arch-d3 的改动**两份**(本仓 `reports/synthesis/arch-d3.html` + 源 `../opknow/20_human_ai_journey.html`)都要改并各自 commit/push。
  - **收尾铁律(2026-06-30 用户明确要求)**:每次改完本项目后,必须同步更新 `AGENTS.md`(本文件)记录最新状态/坑点,并主动 `git add` + `git commit` + `git push`。如果权限/网络导致无法 push,要在最终回复明确说明阻塞原因和已完成到哪一步。
  - **🟢 2026-06-27 改版(防裁剪 + 分页 + 滚动 + 小标题规整)**:
    - **m18 §s4 逐项定义从 3 组拆成 6 组(防裁剪)**:原 `?sec=s4&grp=touch|qual|costout` 三页里 ⑪ 综合那页(costout)最长被裁。`m18-embed.html` 给 11 个 `.mcard` 各加 `data-pg="a..f"`(a=①②官方触达 / b=⑤⑦第三方&自带 / c=③④官方质量 / d=⑥第三方质量 / e=⑧⑨⑩成本产出 / f=⑪综合),embedfix JS 支持 `grp=a..f` 按 `data-pg` 过滤(旧 touch/qual/costout 仍兼容)。deck 对应 6 页 `?sec=s4&grp=a..f`。**并删了 §s3 的「第三步/第四步」**(过三道关筛 + v1–v5.1 演化时间线)——s3 页太长。
    - **时序图页拆两页**:原「时序图 + DJFI 文案」一页 → ① **时序图页**(仿第6页**图左 52% 卡 + 文右**布局,`seq-d3.html?hi=2` + 右栏三类转向触发 `.trig`)② **DJFI 方法论页**。
    - **🔴 DJFI 方法论 = 嵌 `ascend-vs-nvidia-2026-06-13-visual.html` 的 `#method` 楼层、别手搓**:中途手搓过 native 版(`.thg/.thc/.bound/.calc`)被用户打回「丑、信息少」(又一次踩头号铁律),改回 iframe 嵌原页。visual.html 新增 **embed 模式**:`?emb=1&sec=ID` 隐 topnav/l1tabs/netbg/`.floor-hd`、只露该 `section.floor`;`&pg=N` 按 `#method` 子节点上的 `data-pgstart="N"` 标记分屏。⚠ visual.html 不是副本、是源文件本身,直接改即可(无需 cp)。
    - **⚠ 「生硬嵌套」的解法(2026-06-27 二轮,用户参照 #18/ux19-embed 给的标准)**:iframe 嵌原页**默认很生硬**——原网页底色(`--bg` 浅蓝)、白底硬阴影卡(`.ia-find`/`.method` 是网页风)、版式没为 PPT 重组。**四条整改**:① **底色透明**——`html.emb,html.emb body{background:transparent}` 让 deck 的 `.s-gray` 灰底透上来(别留原网页底色);② **卡片换 deck 玻璃风**——embedfix 里把 `.ia-find`/`.method` 覆盖成 `rgba(255,255,255,.55)+玻璃模糊+柔阴影+圆角`(对齐 deck `.card`,去掉白底硬阴影/虚线网页框);③ **居中 + 内容多才滚**——`.floor{min-height:100vh;display:flex;justify-content:center}` + `body{height:100vh;overflow-y:auto}`:短内容垂直居中、长内容随 body 滚不裁切(**滚动只是兜底,优先分页**);④ **分够页**。⚠ body 当滚动容器后,`deckwheelfwd` 的边缘判定要用 `body.scrollTop`(不是 `window.scrollY`,后者恒 0 会误翻页)。**口诀:嵌原页=透明底+套 deck 玻璃卡+居中+分够页;别让它看着像「网页塞进幻灯片」**。
    - **⚠⚠ 两个致命 bug(2026-06-27 三轮,用户暴怒「还有滚动条」「每页非得放昇腾vs英伟达」)**:
      - **① hero 漏露**:embed 模式隐藏其它楼层用的是 `ov.querySelectorAll('section.floor')`——但 **`#hero` 是 `<header class="hero floor">`(header 标签、不是 section)**,选不中、于是「昇腾vs英伟达 均分 77/83、Toolkit下载、取证方法」那整块 hero 跟着 #method 一起露出来(还顶高了页面→滚动条)。**改用 `.floor`**(连 header 一起选)只留目标楼层。**记牢:隐藏楼层一律用 `.floor`、永远别加 `section` 限定**。
      - **② 还有个全局页脚漏露**:`<div class="footer">`(证据素材/反爬 mockup 说明)在所有 tabpanel **之外**,既不是 `.tabpanel` 也不是 `.floor`,故 embed 的隐藏逻辑漏掉它、跟着露出来(也顶高页面)。embed CSS 隐藏清单补上 `.footer`。**记牢:visual.html 里 hero(header)、footer(全局)都在 .floor / tabpanel 之外,embed 要逐个显式隐**。
      - **③ 分组分页仍会溢出→滚动**:把 7 个编号点塞 2–3 页单页太满。先按「一点一页」拆 7 页(`data-pgstart=2..7`);**再按用户「一+二 / 三+四+五」合并 → 最终 4 页**(pg1=一理论+二边界 / pg2=三指标体系+四测量协议+五归一化 / pg3=六锚点表 / pg4=七算例+局限),`data-pgstart="2"`@三、`"3"`@六、`"4"`@七;deck `22b~22e`。合并后单页(尤其 pg2 最密)靠**收紧 embed 卡/盒 padding**(ia-find 11/13、method 11/15、floor 2.4vh、字 12px)留安全余量,实测一屏放下、无滚动条。**铁律:嵌长楼层=按它自己的编号小节分页(可适度合并相邻短节),hero/footer 等楼层外块务必显式隐藏**。
    - **责任归属拆 P1/P2(防裁剪)**:共 **6 部门**,`ar-embed.html?sec=dept` 加 `&pg=1|2`,embedfix 按 `#deptgrid .deptcard` 前 3 / 后 3 切(P1=体验设计/资料/官网平台,P2=产品/研发工具链/社区运营)。⚠ **分页时把 `#deptgrid` 强制改 3 列 `repeat(3,minmax(0,1fr))`**——原 grid 是 2 列,3 卡会换行成 2 行(2+1)变高被裁;3 卡并排一行才一屏放下(2026-06-27 修)。
    - **🔴 嵌入页滚动条兜底(防裁剪通用解,m18-embed + ar-embed 都已加)**:楼层仍超高时,embed `body` 改 `height:100vh + overflow-y:auto + display:block`(去掉旧的 `justify-content:center` 竖直居中——内容**默认顶部对齐、向下滚**;细滚动条默认淡、hover 才明显)。**`deckwheelfwd` 改成 edge-aware**:iframe 内未到顶/底时滚轮只滚自身,**仅滚到顶再上滚 / 到底再下滚才 `postMessage __deckWheel` 翻页**(否则一滚就翻页、看不全)。新增 embed 都照此。
    - **小标题(`.subttl`)规整成「章节 · 「本页内容」」**:原各页 eyebrow 杂(有的写英文 `Per-item definitions`、有的写来源 `opknow 18 §4`)。统一为 `章节名 · 「本页一词概括」`(如 `AI 侧 · 指标体系 · 「综合置信度 ⑪」`、`开发者侧 · 基础体验 · 「责任归属 P1」`)。批量替换用 python 按内容匹配(终端中文显示乱码但读写正常,UTF-8 无 BOM)。
    - **visual.html 顶部 tab 加 hash 定位**:`#overview/#op/#train/#comm/#synth` 直达对应 tab(`showTab` 写 `replaceState`、加载与 `hashchange` 读 hash)。
  - **🟢 结论已重做成「分角色行动方案」(2026-06-30,替换旧 行动建议+责任归属 iframe 页)**:用户要求结论部分**详细到能推动改进、讲完别让人懵**。现结构 = **三角色总览 1 页 + 3 个角色**(`体验设计`紫 / `资料内容`青 / `开发`蓝,把旧 6 部门并成 3)× **8 个行动页**:体验设计=官网与落地/下载与账号/学习与上手/**文档体验**;资料=**文档内容与版本**/社区与内容;开发=机器可读出口/工具与工程。**文档相关板块不能共用一页**:体验设计负责界面、路径、查找、阅读、局部 FAQ、分诊与跳转;资料内容负责正文、版本口径、错误码、依赖矩阵、样例质量。`智能化触点`不是独立板块,只是搜索/FAQ/助手/分诊等横向能力,已拆进文档体验、社区与内容、机器可读出口等真实板块。旧 `ar-embed.html?sec=actions`、`ar-embed.html?sec=dept&pg=1/2` 三页已从 deck 删除,但历史 embed 能力可保留。
    - **版式方案 B(用户拍板,后续微调)**:每个板块页是「左侧决策摘要 + 右侧优先级行动板」,不是平均清单。`.rolewrap` 两列:左 30% `.rgoal` 玻璃决策卡,右 70% `.ameasures` 行动板。`.rgoal` 顶部用 `data-board` 显示 `1.1 · 官网与落地` / `1.4 · 文档体验` / `2.1 · 文档内容与版本` 这类**角色序号 + 角色内板块序号 + 板块名**,不要用全局流水号;**不要写“本页拍板”**。`.rgoal` 不要左描边,右下角用 `--rg-icon` 的淡线性语义图形(入口/下载/学习/搜索/文档/社区/代码/工具),不要再用纯圆。**外层只按优先级分组**:`.ahead.p0/p1/p2` 文案只显示 `P0/P1/P2`,不要横线、不要“先拍板/接着做/后续补齐”等口语;`.rmi:has(.p0)` 横跨两列做大卡,P1/P2 做次级卡。**对象维度只能做卡内小标签**:`.who2.hu`=`开发者`、`.who2.co`=`开发者 + AI`、`.who2.ai`=`AI`,不要再把“给开发者 / 共通 / 给 AI”放到外层标题。为让 CSS 根据角色换色,每个 `.rolewrap` 内放一个隐藏 `.role-chip exp/doc/dev`;页头的 `.role-chip` 仍负责可见角色标签。页头 `.bk-strip` 也跟角色走色:`.head-l:has(.role-chip.exp/doc/dev)` 设置 `--tab-role/--tab-soft`,当前 `.bk.on` 用角色实色,其它 `.bk` 用角色淡底。
    - **结论行动页顶部 tab 可点击(2026-06-30)**:`.bk-strip .bk` 不是装饰,已由 `installBoardTabs()` 自动建立同一组内「板块名 → slide index」映射。映射按 `.bkl` 分组、读取每页 `.bk.on` 的当前板块名,因此插页/页码变化不需要手写目标页码。点击或键盘 Enter/Space 调 `go(target)`,URL hash 会随 `updateCurrent()` 自动同步。新增行动板块页时只要保证同组 `.bkl` 文案一致、当前页对应 tab 带 `.on`,跳转就会自动生效。
    - **内容覆盖口径**:8 页动作已覆盖触点 `rec` 主线(官网入口/导航/选型/规格/下载/登录/安装/学习/示例/ModelZoo/工具/论坛/FAQ/博客/语言)、AI 侧七个问题(版本混乱、自带知识偏薄、第三方少而同质、SPA 抓不到、抓得到不够用、深水区塌方、检索成本尖刺)与内容可用性结论 8 发力点(llms.txt/Markdown/SSR/页面组织/错误码/第三方生态/语料供给等)。设计点 ①–⑤ 已融入具体措施,不再单列 demo。
    - **验证限制**:本地浏览器工具因安全策略拒绝直接访问 `file://.../reports/synthesis/index.html`,未能自动截图新结论页;已做静态校验(脚本语法、页数、旧 iframe 清除、术语残留)。若肉眼打开后某页拥挤,优先微调 `.rolewrap` 列宽、`.rmi` padding/gap、P0 卡数量与 `.rmi-why` 字数。
  - **待办**:① arch-d3 讲解按钮从 iframe 内移到父页外层(用户已要求,未做)② 左右联动——已明确「左侧每条检索线 = 跑一遍整张右侧流程图」(非一线对应一段),方式待定(候选:点左侧检索线→右图高亮该次走的路径/结局,D 受阻杜撰 vs M/X/O/L 收敛终答)。

### 2026-10-13 实验方法七页合入（方案 B）

- 当前 `reports/synthesis/index.html` 为 **69 页**；第 1–4 页保留原封面、立论、信任落差和人机协同时序图。
- **第 5–11 页**直接复用 `opknow/paper/ai-usability/slides/实验方法与过程-20261008/AI可用性研究-实验方法与过程-七页版.html` 的七页精调内容：实验概览、流程与指标、五档评分、评分客观化、问题对、模型执行、Benchmark Skill。保留原文字、SVG、Logo、记录片段及马卡龙配色，不重画、不截图。
- 原第 5–9 页保留并移至 **第 65–69 页**，页眉仅标“备页”；正文收尾页为 **第 64 页**。原结果页现为第 12–13 页，矩阵观测值、公式、评分和后续结论均未重算。用户要求不加不必要备注，已去掉额外的批次解释标签和新增讲者说明，保留原正文与原讲者备注。
- 新方法材料中的 25 组主描述与原数据 26 条不是同一覆盖口径：`opknow/paper/ai-usability/data/README.md` 说明 G 为 ROCm/HIP 迁移类比，保留在数据中但排除出 25 组主描述。原结果另使用原评分口径；维护时不能把插入新方法写成已按新量规重评。
- 合入页是原生可选中文本与 SVG，不加 iframe 或第二套控制栏。局部样式在 `method-deck-styles`，字体使用独立别名 `Method CJK` / `Method Inter` 并内嵌；`method-canvas-runtime` 只负责原 16:9 画布随 resize/fullscreen 等比适配，翻页、概览与全屏沿用综合 deck 原 runtime。
- 插页后须按绝对屏序同步 `.head-r` 和合入页右下页码；不要把合入七页的 01–07 当成综合页码。源页已经删除指标页 Footer、模型页“每次保存”文字及空色条，并完成模型主体居中；后续同步须从最新 HTML 读取。
- 本次保留了用户已有的 `ar-embed.html` 等未提交改动；仅提交综合入口和本说明。验证覆盖 69 页顺序、原内容保留、字体/图片原字节、无重复 ID、脚本语法、单套 runtime 与旧结果不变。

### 2026-10-13 合入方法页自适应与 Skill 页重排

- 第 5–11 页不再整页等比缩放原 PPT：全部使用综合 deck 原有 `.head` / `.head-l` / `.brand .ttl` / `.subttl` / `.head-r`，标题、右上角、页边距与正文其它页面一致；不保留原 PPT 的独立页眉 Tab、灰底背景图和右下重复页码。
- 第 5、8、9、10 页改为作用域内的网页 grid/flex 组件，保留原文与真实 Logo/预览图；窄窗口自动改为两列或单列，正文超出可用高度时在页内滚动。第 6 页流程图、第 7 页评分表仍直接复用原 SVG/可选中文字，按主体边界适配正文区，节点方位与评分内容不变；窄窗口保持图内字可读并允许横向查看。
- 第 11 页以 **准备实验 / 执行实验 / 评分与复核** 三列为主线；任务、生态、模型归入准备列，`process.jsonl` 与 `evaluation.json` 原文归入对应步骤下方，用同色虚线箭头连接。取消外层白框、折角与零散左下说明，保留真实记录展示量、多个输入例子、黑色输入标签及半透明品牌 Logo。
- 新自适应 CSS/JS 为 `method-responsive-styles` / `method-responsive-runtime`，只作用于 `.method-slide`。旧整页 `method-canvas-runtime` 已删除。页内滚动采用边缘转发：内容尚可滚动时不触发 deck 翻页，到边缘再交还原控件。图形适配由局部 ResizeObserver 处理（稳定尺寸修复见下一节），不改变其他 62 页。
- 本轮静态核验覆盖原正文、所有原图字节、69 页页序、备页、局部样式与脚本语法；部署后还需检查桌面与窄窗口、图形适配、页内滚动和概览。


### 2026-10-13 方法图自适应抖动修复

- 第 6–7 页的尺寸容器 `.method-native-shell` 用 flex 分配剩余高度并隔离内容尺寸；新增绝对定位的 `.method-figure-viewport` 专门处理滚动。ResizeObserver 只观察外层 border-box，不能观察受图形尺寸或滚动条影响的 scrollport。
- 缩放内容只占实际图形尺寸，使用 auto margin 居中；保留最小 .9 倍和窄窗口横向滚动。垂直滚动条预留稳定 gutter，缩放留 1px 安全量并统一精度，避免边缘取整反复触发滚动条。
- resize / fullscreen / 字体就绪共用 requestAnimationFrame 合并计算；有效几何未变时不重写样式。后续不得恢复“读滚动容器 client 尺寸，再把子元素填满该尺寸”的反馈结构。
- 本次仅更改方法图局部 CSS / runtime，不改七页文案、配色、页眉、Skill 页结构或其他 62 页。

## 协作规则

- **用中文**交流。
- **视觉/设计类改动先提 2–4 个选项**让用户选(可用 AskUserQuestion),不要直接实现。
- **模拟数据先行**:缺真实结构时用模拟数据/标注 mockup 做成完整楼层,后续替换。
- **事实与口径**:平台、仓库、搜索结果和截图必须经真实来源核验；不得把“官方来源不计第三方”写成“未找到”。模拟内容须明确为示意，不能替代研究事实。
- **竞品分析效率 QCC 根因分析**：非独立首稿的常规修订中，修改 `reports/ict-competitive-analysis-root-cause*.html`、对应底稿或后续对策时，先读 `materials/ict-competitive-analysis/qcc-reference/qcc-methodology-learning.md` 并回看其中对应原图。遵循“目标与主要症结 → 全部候选原因 → 筛选主疑因 → 按预设方法和标准验证 → 汇总已确认要因 → 多方案评价选择 → 5W2H 对策表 → 实施与复测”；鱼骨图不是根因结论，参考案例数据不得当作本课题证据。
- **保留用户文案**:编辑前读取文件最新状态；用户直接改写的文案和未点名内容不得覆盖、删改或随批量重写丢失。
- **材料语言**:不把讨论过程、辩解式说明、内部代号或未经验证的假设写入交付材料；正文采用简洁、书面、可复核的表达。
- **局部改动与视觉核验**:用户点名页面或组件时仅改对应范围，并检查关系表达、对齐、重叠、裁切和文字溢出；新增图片、图标本地化，保证离线浏览与 PDF 导出稳定。
- **每次改完自动收尾(用户偏好,不用再问)**:把新架构/约定/现状/坑同步进本文件 → `git commit`(中文 prefix `feat:`/`fix:`/`style:`/`docs:`)→ push,一气呵成。仓库已建:远程 `github.com/SchihHsin/ascend-vs-nvidia-ux`(main)。纯文案/数值微调可不更本文件,但**仍要 push**。
- **push 固定方法(2026-06-30 已验证成功,别再裸连 SSH 耗时)**:本机 GitHub SSH key 没问题,但当前终端直连 `github.com:22` / `ssh.github.com:443` 会超时或被关;HTTPS 读仓库可通但无写入凭据。终端有代理 `127.0.0.1:7890`,成功 push 的方式是 **SSH over 443 + SOCKS5 代理**:
```
GIT_SSH_COMMAND="ssh -p 443 -o HostName=ssh.github.com -o 'ProxyCommand=nc -x 127.0.0.1:7890 -X 5 %h %p'" git push origin main
```
若要先快速自检,用:
```
ssh -T -p 443 -o HostName=ssh.github.com -o BatchMode=yes -o ConnectTimeout=12 -o 'ProxyCommand=nc -x 127.0.0.1:7890 -X 5 %h %p' git@github.com
```
看到 `Hi SchihHsin! You've successfully authenticated` 即可直接 push。**不要再连续重试普通 `git push origin main`**。
```
# 远程已配置好,直接 push;若换机重建 git 仓:
git init && git add -A && git commit -m "init: 昇腾 vs 英伟达 官网体验竞品分析"
```

## 竞速圈 QCC 汇报（2026-12-29）

- 新任务的首稿和修订均用 `review.py --preflight`：按用户动作及状态（unit）安排同层证据，检查图注、指标用途与重复交互。结构校验后仍需离线逐图核对、试用正常及例外分支。同分不作为优劣或优先级依据。历史记录不补填。对照试跑先固定共同交付标准，区分 AI 自动处理、外部决定或核验与确实阻断的等待；不得按 AI 产量或轮次给设计师计费。单题演练只存本地，不能替代真人计时。
- 交互方案的解释 HTML 不可覆盖报告级 `notes`。断网验收要看到正常页尾和证据限制；公开网页受阻时核对原文、章节和图证，避免用拦截页冒充业务界面。
- 2026-12-30：预研究把 `entry`（资料）与 `start`（实际起点）、`outcome`（任务结果及查证边界）、`change` 与 `outOfScope` 分开；只答网址不可视作确认整份预研究。授权的沙盘另存业务角色答复，`status=演练确认` 只配合 `--rehearsal` 和独立范围使用，交付标示非真人确认。历史记录缺这些项不可倒填。两组从同一句业务原话起跑，只有主动询问才答入口；工作量折算方案提前冻结，单次模拟不作为 30% 目标达成证据。
- 用户要求的竞品分析 Skill 案例试跑（包括改版后重新出样）用独立新对话，不继承当前上下文，不用本会话或子 Agent 代替。Before / After 互相隔离，需求、模型和权限一致。主对话负责统筹、修改 Skill、代码检查与最终验收；试跑的模型配置先与用户商量。
- 项目版竞品分析的评审稿沿用指定公开版 Report PPT。提纲按观点选短句、原图、对照或路径；图解没有额外解释价值就不加。多图不按文件顺序配对；核对不点开时的可读性。计分默认随判断展示，必要时集中对比；只讲取舍时可省略方案演示。其余证据放备查索引，查阅版和历史试跑原件不改。
- 项目版 `.agents/skills/competitive-analysis`：涉及我方业务时，先用 `review.py product.json --product --html product-v1.html` 独立展示定位、用户、能力、当前旅程和业务问题，用户核对后再选对标对象。资料入口不等于改版对象，模拟业务方不代替确认。每个“自身现状”的 `identity` 分开记录入口依据与预研究确认，取证前用 `--brief` 核对，交付时核对直接证据及独立的 `--approved-scope`。CANN Learning Hub 的源仓与昇腾官网学习中心不可混用，原试跑评分不代表源仓体验。
- 竞品分析 Skill 的五项修改见 `materials/ict-competitive-analysis/skill-change-plan.md`。项目版先读业务资料、供设计师初筛和业务方圈选，按任务优先核查获权的演示和文档，有条件才补实操。推荐维度、分层解释与 KEI 试评不能替代用户实测。关键建议可附 `design.plan` 展示拟议交互，勿混入观察或评分。
- 正式材料为 `reports/ict-competitive-analysis-qcc-v2.html`，推演稿为 `reports/ict-competitive-analysis-qcc-simulation.html`。更新试验时同步核对两份汇报与 `reports/ict-competitive-analysis-qcc-verification.md`，不只发布独立报告。
- 两版 #9–35 同步维护。前期访谈 20 次提及、12 月 1 日共创圈出的三个环节、16 个候选原因及 3 项有补做案例的要因分别核对。#28–32 展示五项实施，不反推五个要因。六段用时已含约定的策略、设计示意和交付；建议重写、筛选案例与重组叙事、排版转版分别记为明细，独立制作可交互原型另计。
- #28–32 的“Skill 改动对比”摘录项目版本 `f07b98b` 与 `2c924f5`。#31 的早期原稿来自原版 `#branch dl` 首项和项目版 `#finding-F2 .decision`。#31–32 的运维样稿用 `materials/ict-competitive-analysis/skill-trial/workflow/ops-review.json`：查阅用同级 competitive-report-skill 生成完整四步；汇报用指定公开版 report-ppt-skill 配合 `--story ops-story.json` 只讲 F2。截图取查阅版旅程和汇报版 #1、#3、#4，评分在 #8。内容重组功能不等同人效实测，试用包见 `materials/ict-competitive-analysis/skill-trial/README.md`。
- 两版第 33–34 页与第 35 页右侧共用 `reports/ict-competitive-analysis-developer-trial/` 的早期单题对照。数字追溯到 `results.json`；第 34 页两张局部截图分别来自原版 `#identity .frame` 和项目版 `#finding-F2 .view.marked` 的第一处，原稿更新后重新核对。第 35 页左侧单列本轮新版对两组既有样本的转版复核。Agent 问答、退改及 Token 不能折算成圈员工时。
- 正式版第 38–39 页只汇总六对真实任务。第 38 页两版空表字段保持一致，必要等待中的业务确认、人工查图与核验均为六段用时的明细，不重复加总。推演稿第 36–48 页的虚构数据与真实试点分开。

## 标签页图标(favicon)

- **入口 `index.html` + 主报告 `reports/ascend-vs-nvidia-2026-06-13-visual.html`** 头部各内联了一个 SVG data-URI favicon(`<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,…">`,无外部文件、GitHub Pages 直接生效)。
- 图样 = **红绿双柱**(华为红 `#C8102E` 短柱 + 英伟达绿 `#76B900` 高柱 + 深色基线,白底圆角),呼应「昇腾 vs 英伟达」对比主题。下划线开头的临时稿(`_v.html`/`synthesis/*`)未加。

## DACT 当前交接信息（2026-08）

本节是 DACT 研究仓与本仓之间的交接摘要。它补充前文历史记录，不替换原有视觉报告、综合 deck、取证和踩坑信息。

### 正式命名与研究边界

- 正式名称：**DACT = Developer–AI Collaboration Trajectory，开发者—AI 协同轨迹**。
- `DACM` 是早期讨论名称，今后页面、论文和研究材料统一使用 DACT；如需解释历史文件名，只注明“早期 DACM 命名”，不要把它当作当前框架。
- `DAR（Developer–Agent Ratio）` 是 DACT 中观察某一阶段主体投入/主导关系的比例视图，不是“AI 替代率”，也不表示开发者被 AI 替代的程度。
- DACT 研究的特殊性来自协同过程：开发者如何在直接查资料、请求 Agent、检查证据、补充本机事实、人工接管、验证和回灌之间切换。核心不是 CANN/CUDA 谁更好，不是重新做一遍 AI 可用性审计，也不是测真实 NPU 性能。
- 当前只能写“拟观察”“将分析”；正式用户采集尚未完成，不能把预期模式写成实验发现。

### 源研究文件与层次

| 层次 | 文件 | 可复用内容 |
| --- | --- | --- |
| AI 可用性主报告 | `/Users/hsin/Documents/Coding/opknow/17_official_site_focus.html` | 26 项任务 × 11 项指标矩阵、检索结果与对照数据 |
| AI 可用性方法 | `/Users/hsin/Documents/Coding/opknow/18_metric_definition.html` | 问题对、指标、评分、取证和置信度口径 |
| AI 可用性发现 | `/Users/hsin/Documents/Coding/opknow/19_findings_ux_synthesis.html` | 发现、归因、局限和改进方向 |
| 协同过程原型 | `/Users/hsin/Documents/Coding/opknow/20_human_ai_journey.html` | Agent 检索/综合/回退/收敛、开发者接管、工具和环境事实介入的时序模型；`20` 不是简单连接页 |
| 开发者基础体验 | `/Users/hsin/Documents/Coding/ascend-vs-nvidia-ux/reports/ascend-vs-nvidia-2026-06-13-visual.html` | 开发者门户 7 步生命周期、24 个触点和 DJFI |
| 综合叙事入口 | `/Users/hsin/Documents/Coding/ascend-vs-nvidia-ux/reports/synthesis/index.html` | 把 AI 可用性与开发者基础体验置于同一 Agent 时代叙事中，不是第三套实证研究 |

正确的关系是：`17/18/19` 共同构成 AI 可用性审计，`ascend-vs-nvidia-2026-06-13-visual.html` 构成开发者基础体验研究，`20_human_ai_journey.html` 建模 Agent 与开发者的协同过程，`reports/synthesis/index.html` 是综合表达入口。DACT 在这些证据之上研究“两个知识环境同时存在且不一致时，协同如何发生”。

另，https://schihhsin.github.io/AscendCANN/cann-dashboard/ai-development-behavior-system-report-concise.html#5 的第 5 页“AI 协作开发者旅程图”只作为研究团队的协同行为观察参考；其行为阶段与 D/M/X/O/L 工程节点是不同维度，不作一一映射，也不能当作参与者流程或本研究实测结论。

### 当前研究设计

- **Study 0**：复用已有 AI 可用性审计，界定任务的知识供给条件；不让参与者再次扮演 Agent，也不把 Study 0 写成新的参与者实验。
- **Study 1**：真实项目回放访谈。参与者讲述自己近期项目中如何使用 IDE/CLI、浏览器和 Agent；主持人追问检索、证据、核验、接管、返工和停止点。
- **Study 2**：统一 `AddCustom → PyTorch` 连续工程情境。约 20 名开发者在自己的常用 IDE、CLI、浏览器和 Agent 中完成关键片段，便于比较协同轨迹。
- 统一情境只取算子开发时序中的代表性阶段：`D` 写 Kernel、`M` Tiling/设备事实、`X` 编译/内存、`O` 注册接入、`L` 精度验收。每名参与者不必一次覆盖全部阶段，具体分配由研究团队包控制。
- 没有可供研究统一使用的算卡环境。工程包只提供真实风格的本地代码、命令、阶段性线索和预设日志/结果；不伪装真实算卡运行，不要求 CANN 安装、NPU 编译、部署或性能结果。
- 参与者不需要写计划作业、寻找标准答案或按研究者指定路线操作。应观察自然发生的检索、提问、生成、执行、核验、换源、接管、回退和停止。

### 研究材料仓与页面

DACT 私有源仓：`/Users/hsin/Documents/Coding/dact-chi-study`，远程为 `git@github.com:SchihHsin/dact-chi-study.git`。该仓的 `AGENTS.md` 记录更细的研究协议、编码表、材料字段和 Git 约定。

私有源仓的主要材料：

- `study/dact-CHI-研究材料总览.html`：三入口汇总页，入口为测试提纲、参与者材料、研究团队执行包；卡片使用等比例内容预览图，站内链接打开新标签页。
- `study/dact-CHI-测试提纲.html`：最新 D3 驱动的访谈/任务思维导图。节点、分组高度、文字、分支和连线由同一布局数据生成，修复了旧手工 SVG 的错位；不要用旧 DACM 手工 SVG 版替换。
- `study/dact-CHI-参与者材料.html`：知情同意、背景问卷、真实项目回放、连续工程任务、任务后回顾；选项控件、可填写补充和终端命令复制按钮已纳入。
- `study/dact-CHI-研究团队执行包.html`：主持话术、追问、情境控制、事件编码、DAR 记录、伦理和访谈后整理；事件记录可连续追加，必须能回指录音、录屏、Agent 对话、终端、页面或日志。
- `study/assets/`：D3 vendor、提纲预览图及可编辑研究图；图表源文件优先于 PNG，PNG 只作为预览/证据。
- `study/fixtures/addcustom-pytorch/` 或对应工程 ZIP：统一 AddCustom 工程情境。命令只是本地模拟线索，不代表真实算卡执行。

材料语言和交互约定：参与者页面不显示参与者编号、日期、内部“不能记录/引用”规则或辩解式语句；研究团队在结束时按同意范围处理删除、引用和脱敏。参与者输入停止约 3 秒后自动保存，不要求手动下载后发送。

### Supabase 在线保存

- 项目地址：`https://yrivnkemmmtuthqqozwe.supabase.co`。
- 前端配置：`/Users/hsin/Documents/Coding/dact-chi-study/study/supabase-config.js`；这里只能使用 publishable/anon key，不能放 service role key。
- 表：`participant_snapshots`；schema：`/Users/hsin/Documents/Coding/dact-chi-study/data/schema/supabase.sql`。
- 采用仅追加快照：匿名客户端只允许 `INSERT`；浏览器不能 `SELECT`、`UPDATE`、`DELETE`。研究团队从 Supabase Dashboard 查看和导出。
- 断网时用 `localStorage` 降级；恢复后可继续提交。真实参与者数据、录屏、转录和身份映射不得进入 Git。
- 接口已验证：表存在，匿名读取被 RLS 拒绝，页面使用的 `POST + Prefer: return=minimal` 返回 `HTTP 201`。库中已有一条 `payload.test=true` 的测试快照，分析时必须过滤。

### GitHub Pages 发布

GitHub Free 私有仓不能直接按当前账号设置发布 Pages，因此采用“私有源仓 + 公开发布副本”：

- 私有源仓：`dact-chi-study`，保存研究材料和代码；
- 公开发布副本：本仓库的 `dact/` 目录，只放 Pages 所需的脱敏静态材料和工程包；
- 公开入口：`https://schihhsin.github.io/ascend-vs-nvidia-ux/dact/`；
- 研究总览：`https://schihhsin.github.io/ascend-vs-nvidia-ux/dact/dact-CHI-%E7%A0%94%E7%A9%B6%E6%9D%90%E6%96%99%E6%80%BB%E8%A7%88.html`；
- 测试提纲：`https://schihhsin.github.io/ascend-vs-nvidia-ux/dact/dact-CHI-%E6%B5%8B%E8%AF%95%E6%8F%90%E7%BA%B2.html`。

私有源仓关键已推送提交包括：`6b4618a` 初始化研究仓与协作约定、`b2ecf6f` 上游研究来源、`c4ffb5e` 修正源研究层次、`84cfbdc` 自动保存与研究材料、`3131093` Supabase 公钥、`590b59f` D3 测试提纲和错位修复。公开副本关键提交包括：`a35c7d5` 参与者入口、`637fd3b` 最新测试提纲与材料同步。

### 最新提纲的 D3 维护规则

- 本地 vendor：`study/assets/vendor/d3.v7.9.0.min.js`；部署环境可以使用 CDN，但本地 HTTP 和 Pages 验证要保持脚本来源一致，避免重复加载或 `file://` 安全策略导致白图。
- 最新版本已使用布局数据动态计算：分组高度、叶节点位置、主题节点位置、连线端点一并生成；此前 `const top` 与浏览器全局 `window.top` 冲突，已改为 `startY`。
- 修改提纲时只改 D3 数据和布局函数，不回退到手工 SVG 坐标。用本地 HTTP 服务或 Pages 验证，不以直接 `file://` 打开失败作为布局判断。
- 预览图留存于 `study/assets/dact-study-outline-preview.png`；它是预览，不是可编辑源。

### 当前未完成项与证据边界

- 20 人正式采集尚未完成，pilot 是否能找到尚未确定；不得在论文、汇报或页面中声称已有用户发现、协同模式或完成率。
- 当前没有真实算卡运行记录；所有本地脚本、错误、日志和阶段结果都必须标明为模拟情境线索或预设结果。
- 后续分析应输出结构化事件表、参与者轨迹、DAR/阶段变量、跨条件比较和论文发现；不要把参与者意见简单汇总成满意度调查。
- 论文先维护中文初稿，再转英文；CHI 投稿模板、截止日期和投稿版本须以当年 CHI 官方 CFP 为准，不要把旧计划日期当成已确认截止日期。

### DACT 工作区的收尾规则

- 每次实质性修改后，先检查主仓库状态，只暂存本次涉及的文件；保留用户已有的未提交改动，不得 `reset --hard`、`checkout --` 或覆盖旧仓库脏文件。
- 本仓库与私有 `dact-chi-study` 是独立仓库；修改哪一个就在哪一个仓库提交和 push，不要把另一仓的文件混入提交。
- DACT 研究材料发生架构、命名、数据保存、发布或研究设计变化时，必须同步更新本文件和对应私有仓 `AGENTS.md`。仅改主项目其他页面时，也应遵守本文件已有“每次改完 push”的用户偏好。
- 主仓提交前确认只包含 `AGENTS.md`/`agents.md` 或明确点名的文件；主仓存在大量历史和用户未提交改动，不能一并提交。
- push 使用已验证的 SSH over 443 + SOCKS5 代理：
  ```bash
  GIT_SSH_COMMAND="ssh -p 443 -o HostName=ssh.github.com -o ProxyCommand='nc -x 127.0.0.1:7890 -X 5 %h %p'" git push origin main
  ```
