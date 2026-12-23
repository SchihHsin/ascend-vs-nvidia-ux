# 完整任务的交付与复核

## 正式交付 HTML

短问答不写文件。完整任务由分析者自己整理 [格式示例](../assets/example.json) 所示的 JSON，存为工作区 `materials/{项目}/review-v1.json`。示例虚构，只展示字段，不是产品证据。人不用填 JSON；在搜集时直接积累这个索引，不另抄一份。保留原始图片、原文摘录或片段的复核位置。业务范围和反馈记在跟踪表。

- scope：decision 决策、role 角色、conditions 触发/权限/业务规则、acceptance 验收点；products、tasks 和 exclude 分别是入选对象、必看任务和明确排除的名称列表。暂无排除用空列表。按同一组对象可比的任务组织；名单不同就分开记录。
- evidence：以稳定 ID 为键。每项写 product、task、kind、source（原链接或可复核的文件名）、location（具体位置）、date、context（版本与权限）、observed（看到什么、没看到什么）。日期未知写明，不编造。kind 取 截图 / 文档 / 实操 / 视频 / 抽帧 / 字幕 / 宣传 / 受阻 / 未找到。实操、视频、抽帧再写 before、action、feedback、after，缺失的环节明确写未知。视频或抽帧附 seconds 数组，依次为起始、动作和结束的秒数。
- findings：每项含 task、refs（引用 ID 列表）、claim（直接回答）、impact、condition、advice、fallback、verify。status 取 观察 / 操作实测 / 假设 / 证据不足。观察要求各方均有直接依据；操作实测要求各方均有操作记录。证据不足仍要引用实际尝试记录，建议写补查办法。未验证的影响和建议标清假设。不要把未知写成否。
- 工具只做结构检查：不会联网或读图，也不能验证语义、越界的自由文本、实际有效性或业务授权。亲自打开证据并核对措辞、访问权限与建议前提。输出内容需检查隐私后再分享。

令 SKILL 指向本技能目录。用 Python 3.9+ 直接生成可离线打开的 HTML。准备好输出目录，文件名为 reports/{项目}-{YYYY-MM-DD}-v{N}.html。只运行检查脚本而不指定 --html 只能预览核对表，不算交付。示例（按实际情况替换日期与版本）：

```sh
python3 -B "$SKILL/scripts/review.py" materials/demo/review-v1.json --html reports/demo-2026-12-23-v1.html --edition "2026-12-23 · v1 · 待评审" --image E1=materials/demo/甲.png
python3 -B "$SKILL/scripts/review.py" materials/demo/review-v2.json --previous materials/demo/review-v1.json --change F1 --html reports/demo-2026-12-23-v2.html --edition "2026-12-23 · v2 · 待复核" --image E1=materials/demo/甲.png
```

首条命令生成带判断编号、适用条件、建议、复核位置和验证方法的报告。用 --summary 传入一两句已核对的结论或建议；证据局限与共同验证条件用 --notes 写到页尾，不堆在首屏。逐条用 --image 编号=本地文件 绑定允许分享的 PNG、JPEG 或 WebP；同一原图可对应多个编号，仅内嵌一次。脚本不会从记录中自动读取文件或下载资料。分享前核查文件名、来源链接和图中信息，排除私密内容。若没有授权图，注明可查位置及限制。

评审后先确认修改边界，复制为下一版并只改受影响项，再用第二条复核。每个获准修改或必须重验的判断重复传一个 --change；删除也要授权。若证据被多个判断引用，先逐一复核，超出约定时先征询，不为通过检查自行扩大名单。范围变动须经确认后加 --rescope 并复核所有判断。用同样的授权素材重新生成修订稿。已有定制 HTML 则保留原版式、交互与未改内容，复制升版后局部更新，不以模板覆盖。最终再对比两版 HTML 的可见内容及证据，列出实际改了什么、保留了什么、未解决什么。

## 可选：试点记录

以收到需求至业务验收交付为边界；逐个工作时段录入，跨天按工作时段切开。UTF-8 CSV；下行只是格式示例。

```csv
task,stage,kind,start,end
A1,接题,工作,2026-12-01T09:00:00+08:00,2026-12-01T09:25:00+08:00
```

运行 `python3 "$SKILL/scripts/time_summary.py" 记录.csv`。每道题用独立匿名 task。stage 为 接题、选例、收集、对照、建议、交付；kind 为 工作、必要等待、返工、排除。排除段从该任务所有阶段扣除，用于休息、无关事务和单独的设计制作。重叠只算一次，缺阶段不报总数。另记参与者工时、工具维护和验收决定。

同人配两道同难度任务，交叉安排先后，资料权限、模型和盲审验收标准一致。未通过则继续记录到交付。比较完整配对的两组均值，用 1 − 改进均值 / 现行均值；基线非正、缺测或尚未验收不下结论。另报首轮保留、补查、重做情况，不用生成用时代替。
