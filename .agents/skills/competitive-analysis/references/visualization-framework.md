# 多章节竞品报告：内容选型

先按[主流程](../SKILL.md)完成业务对齐、来源核对、分层分析和建议，再按[交付场景](visualize.md)选择查阅或汇报。下列结构仅用于组织已核实的材料，不能据此推断产品事实或补造数据。

## 1. 从业务决策选择主线

| 主线 | 适合回答 | 内容组织 |
| --- | --- | --- |
| S1 体验旅程 | 用户在哪一步无法继续？ | 角色和完成条件 → 旅程及关键触点 → 逐步对照与影响 |
| S2 功能全景 | 哪些能力值得做？ | 用户需要 → 能力分组与覆盖 → 代表流程与取舍 |
| S3 设计语言 | 哪种呈现适合当前任务？ | 信息层级 → 典型组件与状态 → 适用限制和可验证方向 |
| S4 能力架构 | 现有环境能否接入？ | 前提与版本 → 能力、接口与依赖 → 实际接入或验证缺口 |
| S5 竞争格局 | 哪些业务做法值得参考？ | 可比性与市场范围 → 定位依据与差异 → 对决策的启示 |

可以组合主线，但同一件事只展开一次，其余位置指向对应证据。只在有真实情绪记录时展示情绪。没有可比的测量条件时保留定性判断，不画雷达图或填零。

## 2. 在两种场景复用内容

查阅版按[滚动模板](../../competitive-report-skill/SKILL.md)用同页锚点、可展开明细和原图，不拆子文件、不限制章节高度；汇报版按[指定公开模板](visualize.md)选重点，内容过多时拆页。每次只做所需的单文件 HTML。先给结论与边界，再给同任务的证据和建议。模板示例中的类名与数字均为示意，不覆盖相应视觉 Skill 的规范。

## 3. 表达方式

### 3.1 角色视角 → 分析维度

骨架确定后，再用下表确定各模式内部的具体分析维度。不同角色使用同一模式（如 P1 对比表），写的行维度和 P10 雷达图的轴完全不同：

| 角色视角 | 优先模式 | P1 对比表的典型行维度 | P10 雷达图的典型轴 |
|---------|---------|-------------------|--------------------|
| **PM** | P4 覆盖矩阵、P3 定位图谱、P1 | 价格档位 · 免费配额 · 付费转化门槛 · 团队协作 · 企业级功能 | 功能完整度 · 定价竞争力 · 扩展性 · 生态丰富度 · 上手门槛 |
| **UX** | P5 任务流对比、P2 并排原图、P1 | 步骤数 · 错误恢复路径 · 空态设计 · 帮助引导 · 操作反馈时机 | 任务完成效率 · 错误容忍度 · 新手友好度 · 一致性 · 情感质量 |
| **UI** | P6 设计语言图板、P2 并排原图、P8 | 视觉密度 · 颜色语义 · 组件风格 · 动效哲学 · 信息层级策略 | 视觉一致性 · 品牌辨识度 · 信息密度 · 交互精致度 · 可访问性 |
| **Tech** | P4 覆盖矩阵（API 维度）、P1、P10 | 认证方式 · API 速率限制 · SDK 覆盖语言 · Webhook 支持 · 文档完整度 | 能力广度 · 性能/延迟 · 可靠性 · 开发者体验 · 集成生态 |
| **Strategy** | P3 定位图谱、P7 用户声音墙、P10 | 目标用户段 · 增长策略 · 商业模式 · 定价杠杆 · 社区/生态 | 市场覆盖度 · 品牌认知度 · 护城河强度 · 增长潜力 · 差异化程度 |

**多角色混合时**：次要角色的维度可作为内容页的补充行，但不要让一张对比表同时承载 PM + Tech + UX 的所有维度——那是三张表的内容，不是一张。

### 3.2 洞察类型 → 模式选择

每个触点/洞察，先判断核心信息是什么，再选模式：

| 洞察类型 | 最需要回答的问题 | 推荐模式 |
|---------|--------------|---------|
| 多产品在同一维度有不同解法 | 各家具体怎么做？优劣是什么？ | **P1** 多产品对比表 |
| 视觉/界面差异本身是洞察 | 这两种界面长什么样？取舍是什么？ | **P2** 并排原图 + 标注 |
| 产品在某轴上各有哲学取舍 | 各家处于什么定位？ | **P3** 定位图谱 |
| 关注功能覆盖的广度 | 谁有谁没有？覆盖度多少？ | **P4** 功能覆盖矩阵 |
| 完成同一任务的路径步骤不同 | 流程长度/断点/聚合点在哪里？ | **P5** 任务流对比 |
| 设计语言/视觉系统本身是主题 | 色彩/字体/间距/组件风格有什么取舍？ | **P6** 设计语言图板 |
| 用户反馈/情感分布是证据 | 真实用户怎么说？正负集中点在哪？ | **P7** 用户声音墙 |
| 某条洞察是跨触点综合结论 | 背后的 why + 如何复用？ | **P8** 洞察卡片 |
| 需要形成设计决策/行动建议 | 我们应该怎么做？ | **P9** 推荐方向页 |
| 多维度综合评分对比 | 各家在多个维度上的相对强弱？ | **P10** 雷达图 |

**不要**因为「上一个触点用了对比表」就把所有触点都塞进对比表——每次都从洞察本身出发选模式。

### 3.3 模式规格

---

#### P1 多产品对比表

**适用**：多产品在同一触点的做法需要逐维度对齐比较；各家解法差异在「机制和取舍」层面，而非视觉层面。
**约束**：按相同维度对齐，需投屏时过长的表分组展示。

```html
<section class="floor" id="{tp-id}">
  <header class="floor-head">
    <span class="tp-id">{tp-id}</span>
    <h2>{触点名}</h2>
    <p class="tp-context">阶段：{阶段} · 维度：{维度}</p>
  </header>
  <div class="floor-body">
    <table class="cmp">
      <thead>
        <tr>
          <th class="row-label"></th>
          <th><span class="ph-name">{产品A}</span><span class="ph-sub">{做法一句话}</span></th>
          <!-- 每个产品一列 -->
        </tr>
      </thead>
      <tbody>
        <!-- 行维度来自 Stage 3 的分析角度，不要硬套固定集合 -->
        <!-- 示例维度：可以是「错误处理/空态/帮助引导」，也可以是「定价策略/用户门槛」 -->
        <tr><th>{分析维度1}</th><td><!-- mockup 或文字 --></td><td>...</td></tr>
        <tr><th>{分析维度2}</th><td>...</td><td>...</td></tr>
        <tr class="pros"><th>优势</th><td>+ ...<br>+ ...</td><td>...</td></tr>
        <tr class="cons"><th>劣势</th><td>− ...<br>− ...</td><td>...</td></tr>
        <tr class="summary"><th>一句话总结</th><td>...</td><td>...</td></tr>
      </tbody>
    </table>
  </div>
  <footer class="tension">
    <strong>核心张力：</strong>{设计矛盾} · <strong>推荐：</strong>{方向}
  </footer>
</section>
```

> 维度行由 Stage 3 的分析决定，不强制「界面形态/核心机制/优势/劣势/一句话总结」这五行。同一张表内所有产品使用相同的维度集合；只有经确认才标「无此功能」，未查到、受阻和不适用分开说明。

---

#### P2 并排原图 + 标注

**适用**：视觉差异本身是洞察——对比表的文字无法替代视觉证据；各产品界面形态明显不同且背后取舍明确。
**约束**：最多 3 个产品并排；超过 3 个改用 P1 对比表。

```html
<section class="floor cmp-visual" id="{tp-id}">
  <header class="floor-head">
    <h2>{触点名} — 视觉对比</h2>
  </header>
  <div class="floor-body cols-{N}">
    <div class="col">
      <div class="label-top">{产品A}</div>
      <!-- 已授权的原图与操作标注；缺图时说明原因 -->
      <p class="annotation"><strong>{做法核心}</strong> — {取舍说明，一句话}</p>
    </div>
    <!-- 每个产品一列 -->
  </div>
  <footer class="tension">
    <strong>核心张力：</strong>{设计矛盾} · <strong>推荐：</strong>{方向}
  </footer>
</section>
```

---

#### P3 定位图谱

**适用**：产品之间存在明显的哲学/市场/体验取向差异，可以用两条轴描述（Strategy/PM 视角常见）。
**例**：X 轴「自动化←→可控性」，Y 轴「面向个人←→面向团队」。

```html
<section class="floor" id="positioning">
  <header class="floor-head">
    <h2>{维度1} × {维度2} 定位图谱</h2>
    <p class="tp-context">{说明两轴的含义及评判依据}</p>
  </header>
  <div class="floor-body positioning-layout">
    <svg class="positioning-map" viewBox="0 0 600 400">
      <line x1="40" y1="200" x2="560" y2="200" class="axis"/>
      <line x1="300" y1="20" x2="300" y2="380" class="axis"/>
      <text x="560" y="195" class="axis-label axis-right">{X正向}</text>
      <text x="40"  y="195" class="axis-label axis-left">{X负向}</text>
      <text x="300" y="18"  class="axis-label axis-top">{Y正向}</text>
      <text x="300" y="395" class="axis-label axis-bottom">{Y负向}</text>
      <g class="product-dot">
        <circle cx="{x}" cy="{y}" r="10"/>
        <text dx="14" dy="4">{产品A}</text>
      </g>
      <!-- 每个产品一个点 -->
    </svg>
    <p class="map-insight">{一句话说明图谱的核心发现}</p>
  </div>
</section>
```

---

#### P4 功能覆盖矩阵

**适用**：PM 视角，关注功能覆盖广度（谁有谁没有）而非各家做法深度。
**符号**：✓ 有 / △ 部分/有限 / — 无。

```html
<section class="floor" id="coverage-{domain}">
  <header class="floor-head">
    <h2>{功能域} 覆盖矩阵</h2>
  </header>
  <div class="floor-body">
    <table class="coverage-matrix">
      <thead>
        <tr>
          <th>功能</th>
          <th>{产品A}</th><th>{产品B}</th><th>{产品C}</th>
        </tr>
      </thead>
      <tbody>
        <!-- 功能点分组时用 <tr class="group-header"><td colspan="N">{分组名}</td></tr> -->
        <tr>
          <td class="feat-name">{功能点}</td>
          <td class="yes">✓</td><td class="partial">△</td><td class="no">—</td>
        </tr>
      </tbody>
    </table>
  </div>
</section>
```

---

#### P5 任务流对比

**适用**：UX 视角，核心洞察是「完成同一任务，各家步骤数/路径/断点差异显著」。
**布局**：每个产品一行，横向铺步骤气泡；断点用红色，聚合/简化点用绿色标出。

```html
<section class="floor" id="flow-{task}">
  <header class="floor-head">
    <h2>{任务名} — 路径对比</h2>
    <p class="tp-context">{说明起点与终点的定义}</p>
  </header>
  <div class="floor-body flow-rows">
    <div class="flow-row">
      <span class="flow-label">{产品A}</span>
      <div class="steps">
        <div class="step">{步骤1}</div>
        <div class="step friction">{摩擦点}</div>
        <div class="step">{步骤N}</div>
      </div>
    </div>
    <!-- 每个产品一行 -->
  </div>
  <p class="flow-summary">{结论：步骤数对比 + 关键断点位置}</p>
</section>
```

---

#### P6 设计语言图板

**适用**：UI 视角，对比对象是「设计系统/视觉语言」本身（色系、字体、间距、组件风格、动效哲学）。
**布局**：每个产品一列，每行一个设计维度。

```html
<section class="floor" id="design-language">
  <header class="floor-head">
    <h2>设计语言对比</h2>
  </header>
  <div class="floor-body lang-grid cols-{N}">
    <div class="lang-col">
      <div class="brand-label">{产品A}</div>
      <div class="color-swatches">
        <span class="swatch" style="background:{hex}" title="{色彩语义}"></span>
      </div>
      <div class="type-sample" style="font-family:{font}">{字体样本文字}</div>
      <div class="comp-sample"><!-- 核心组件 CSS 实现 --></div>
      <div class="keywords">{关键词标签，如「极简/严肃/工具感」}</div>
    </div>
  </div>
</section>
```

---

#### P7 用户声音墙

**适用**：关键洞察来自用户反馈（评论/评测/社区讨论），情感分布本身是分析证据。
**布局**：引言卡片网格，按情感（正向/负向）或主题分组。

```html
<section class="floor" id="user-voice-{product}">
  <header class="floor-head">
    <h2>{产品} 用户声音 — {主题}</h2>
  </header>
  <div class="floor-body quotes-grid">
    <div class="quote-card positive">
      <p class="q-text">"{引文}"</p>
      <span class="q-source">{来源平台} · {日期}</span>
    </div>
    <div class="quote-card negative">
      <p class="q-text">"{引文}"</p>
      <span class="q-source">{来源平台} · {日期}</span>
    </div>
  </div>
  <p class="voice-summary">{一句话总结情感分布的核心发现}</p>
</section>
```

---

#### P8 洞察卡片（Highlight）

**适用**：跨触点综合洞察，一条洞察本身就是一屏的主角；区别于触点对比页（那是「这个触点各家怎么做」，这是「有一条规律贯穿多个触点」）。

```html
<section class="floor highlight" id="hl-{N}">
  <div class="hl-num">0{N}</div>
  <div class="hl-body">
    <h2>{亮点标题：一句话说清价值}</h2>
    <p class="why">{为什么重要——设计原理或用户价值，不是描述「是什么」}</p>
    <div class="evidence">
      <!-- 视觉证据：mockup 变体 / 截图 / 对比图 -->
    </div>
  </div>
</section>
```

**入选标准**（同时满足三条）：
1. 解决了旅程中的关键摩擦点（附步骤和证据）
2. 与竞品有明显差异化（不是行业人均都做的事）
3. 背后有可解释的设计原理（不是「碰巧好看」）

---

#### P9 推荐方向页

**适用**：基于洞察形成设计决策建议，让报告回答「我们应该怎么做」。内部研究/纯学习目的可省略；需要推动落地时必须有。
**布局**：先定位已有页面和改动处，再展示[可试用的方案](delivery.md#建议与交互-demo)及验证方法。界面建议用业务字段、控件和具体反馈表达，关键分支并列；仅补查或暂缓时不虚构界面。

```html
<section class="floor proposal" id="proposal-{scope}">
  <header class="floor-head">
    <h2>{触点/场景} — 推荐方向</h2>
  </header>
  <div class="floor-body two-col">
    <div class="col-left">
      <p class="principle">{核心理念，一句话定调}</p>
      <ol class="suggestions">
        <li><strong>{建议1}</strong>——因为 {理由}，所以 {预期效果}</li>
        <!-- 3 条具体建议 -->
      </ol>
    </div>
    <div class="col-right">
      <!-- 推荐方案的多状态 mockup（idle / active / done / failed 等） -->
    </div>
  </div>
</section>
```

---

#### P10 雷达图

**适用**：多维度综合评分比较（5-8 个维度），每个维度可量化或可评级。
**警告**：只在维度间确实可以用统一量级评分时用；否则对比表更诚实。

```html
<section class="floor" id="radar-{scope}">
  <header class="floor-head">
    <h2>{分析域} 综合评分</h2>
    <p class="tp-context">{评分维度说明及实际计分标准}</p>
  </header>
  <div class="floor-body radar-layout">
    <svg class="radar" viewBox="0 0 400 400">
      <!-- 网格线、轴线（N条）、标签、polygon per product -->
    </svg>
    <div class="radar-legend">
      <!-- 每个产品色块 + 名称 + 总分 -->
    </div>
  </div>
</section>
```

---

### 3.4 开发规格页（可选）

为前端可直接落地的关键组件提供规格：

```typescript
interface {ComponentName} {
  // Props
  prop1: Type;       // 默认值，含义
  prop2?: Type;      // 可选

  // Events
  onChange?: (value: Type) => void;
}

// 状态机
type Status = 'idle' | 'active' | 'done' | 'failed';

// 状态转移表
// 事件         | 触发条件        | 转移到     | 副作用
// submit       | input ≠ ''      | active     | 调用 API
// success      | API 200         | done       | 显示结果
// error        | API !2xx        | failed     | 显示错误 + 重试按钮
```

**必含部分**：
- Props 列表（类型 + 默认值 + 说明）
- 事件签名
- 状态机（所有状态 + 转移条件 + 副作用）
- 边界条件（空态、加载中、错误、超长输入、网络断开等）

### 3.5 经验分享页（可选）

只在需要对外分享时做。结构通常是：
1. 一张图说清核心发现
2. 有证据支持的关键洞察
3. 一句话行动呼吁

不要塞太多——分享版本是「最浓缩 5 分钟」，不是完整报告的复刻。

## 4. 方案示意（按需）

对照现状用已授权的真实截图、视频关键帧或文档原文。设计示意只用于解释建议，在近旁注明“方案示意，未经实测”。以下示例仅供讨论交互，不能用作现状证据。

### 4.1 Browser Mockup（Web 应用）

```html
<div class="mw">
  <div class="mwbar">
    <div class="mdt r"></div><div class="mdt y"></div><div class="mdt g"></div>
    <div class="mwurl">https://{domain}/{path}</div>
  </div>
  <div class="mwb">
    <!-- 页面截面，可用 CSS 网格/flex 布局还原 -->
  </div>
</div>
```

### 4.2 Mobile Mockup（移动 App）

```html
<div class="mm">
  <div class="mmnotch"></div>
  <div class="mmscreen">
    <div class="mmstatus">9:41 ●●● 100%</div>
    <!-- App 内容 -->
    <div class="mmbar"></div>
  </div>
</div>
```

宽度通常 280-320px，aspect-ratio 9:19.5。

### 4.3 Component Mockup（裸组件）

只展示组件本身，不带任何 chrome/frame。适用于：按钮、表单、卡片、Toast、Modal 等纯组件级对比。

```html
<div class="mc">
  <!-- 组件 HTML，加 box-shadow 凸显 -->
</div>
```

## 5. 交付前检查

核对摘要、每项建议与原证据、适用条件、版本和未知项；任何量化结果都要能回查到任务、判定标准与原始记录。按[场景验收](visualize.md#验收)检查离线打开、导航和图片交互。转版时核对两版保留的判断、引用和分数，无需重复搜集。
