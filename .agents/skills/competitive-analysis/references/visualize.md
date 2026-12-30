# 从分析结果到独立 HTML

## 先选交付场景

- 工作中快速对齐、设计讨论、日常查阅：读同级 [competitive-report-skill](../../competitive-report-skill/SKILL.md)，用其模板生成自然滚动单文件。全景研究需要安排多章节时再读[内容选型](visualization-framework.md)，选取适用的对照方式，不强制旅程或打分。
- 业务汇报、正式评审、网页 PPT：读 [SchihHsin/report-ppt-skill 公开版](https://github.com/SchihHsin/report-ppt-skill/tree/a36cbff394ce616a306777108a9ec22089a59961) 的 SKILL.md 和本次需要的公开参考。使用同版本 `assets/deck-template.html`，不走本机同名 Skill、个人副本或其他演讲模板。
- 未指定时优先查阅。用户要从已有查阅版改为汇报，读取跟踪表中的同版记录、摘要、局限与授权素材，只生成汇报，不覆盖查阅版。反向同理。纯转版不重复发起研究或修改已确认的评分标准。记录和报告不一致时先查清哪个版本已确认。

## 两条路径，复用同一份材料

`SKILL` 为本分析 Skill 的目录。下列命令择一运行。含自身现状时追加 `--approved-scope scope.json`，核对[我方产品与改版范围](delivery.md#我方产品确认)。按交付需要追加授权的 `--image ID=路径`（可重复）及必要的 `--summary`、`--edition`、`--notes`。图片授权不随对外受众自动扩大。未授权时保留判断限制，不嵌入图像。

```sh
python3 -B "$SKILL/scripts/review.py" review.json --format read --html report-v1.html
python3 -B "$SKILL/scripts/review.py" review.json --format deck --deck-template "$PUBLIC/assets/deck-template.html" --story story.json --html briefing-v1.html
```

`PUBLIC` 指上面的公开提交在独立缓存中的只读副本。无缓存时通过 GitHub 获取指定提交下所需文件或使用下面的命令（目标为空的新临时目录，不能指向个人 Skill）：

```sh
git clone --no-checkout --filter=blob:none https://github.com/SchihHsin/report-ppt-skill.git "$PUBLIC"
git -C "$PUBLIC" switch --detach a36cbff394ce616a306777108a9ec22089a59961
```

脚本本身不联网，校验公开模板摘要后才会嵌入代码。取不到指定版本或摘要不符就说明缺什么，不能静默换版。生成的 HTML 不依赖模板目录和外网。

## 汇报取舍

由执行分析的 AI 根据已确认材料起草[提纲](../assets/story-example.json)，不要求业务方填表。先定 audience（听众）、decision（这次要作的决定）、takeaway（有边界的主张）。在 main 里按说服顺序选择判断，每项写 id、headline（换成听众能直接理解的一句话）、relevance（为何影响取舍）。不能删去会改变决策的反例，必要时将反例也选入 main。区分已观察的差异、推断和建议。

例如，设计师按四个步骤核查端口；业务负责人只需要决定是否加“继续排查”入口。汇报选第二步，先提建议，再展示两边都只点一次却要从不同位置找入口，最后讨论交互方案与验证。不能据此声称用户更快。若换成技术评审，优先讲何时能唯一确定下一段、分支和缺测时如何处理，不能沿用同一套摘要。

脚本核对编号，按“决策摘要 → 关键发现 → 设计方案 → 备查依据”组织。每项只在主线展示首组对照，按任务把最能说明问题的证据排在前面；操作记录通过按钮查看，其余引用、计分和解释在备查。未选项的详情和图片不打包。提纲与研究记录分存，脚本不能核实新措辞是否忠于原文，须逐项反查。纯定性比较不放评分页。

`--story` 只用于翻页 HTML，不与 `--summary` 或 `--focus` 并用。沿用旧提纲时仍可重复传 `--focus` 按编号选例，不传则保留全部。只按编号筛选不能代替针对受众组织内容。

适配器保留公开版模板的翻页、导航、三列缩略图总览、底部悬浮控件、全屏和页码定位。已有精调报告、原型或非任务型材料不适合记录格式时，直接按所选视觉 Skill 编排原件，不能把定制 HTML 覆盖为通用模板。

## 验收

- 从引用的每条判断反查原记录，核对产品、版本、所见、得分、限制、截图及视频时间。实操和模拟分开。原图、标注、显示范围与任务匹配。
- 查阅：桌面和手机上先不操作读一遍，检查旅程在首页对照之前、各家画面和分数并列、建议分支可见。再验证导航定位、分数直达依据、原图放大、Demo 操作与重置。汇报：在 1280×720 和 1440×900 核查溢出、章节、前进后退、缩略图、全屏、深链接和原图放大。过密时只取必要判断或拆分，不缩正文。
- 断网验证 HTML 可单独打开。只交付本次所需文件，记录版本、受众和业务方实际反馈。
