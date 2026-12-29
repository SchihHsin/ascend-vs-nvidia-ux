# 从分析结果到独立 HTML

## 先选交付场景

- 工作中快速对齐、设计讨论、日常查阅：读同级 [competitive-report-skill](../../competitive-report-skill/SKILL.md)，用其模板生成自然滚动单文件。全景研究需要安排多章节时再读[内容选型](visualization-framework.md)，选取适用的对照方式，不强制旅程或打分。
- 业务汇报、正式评审、网页 PPT：读 [SchihHsin/report-ppt-skill 公开版](https://github.com/SchihHsin/report-ppt-skill/tree/a36cbff394ce616a306777108a9ec22089a59961) 的 SKILL.md 和本次需要的公开参考。使用同版本 `assets/deck-template.html`，不走本机同名 Skill、个人副本或其他演讲模板。
- 未指定时优先查阅。用户要从已有查阅版改为汇报，读取跟踪表中的同版记录、摘要、局限与授权素材，只生成汇报，不覆盖查阅版。反向同理。纯转版不重复发起研究或修改已确认的评分标准。记录和报告不一致时先查清哪个版本已确认。

## 两条路径，复用同一份材料

`SKILL` 为本分析 Skill 的目录。下列命令择一运行，按[交付说明](delivery.md)追加授权的 `--image ID=路径`（可重复）及必要的 `--summary`、`--edition`、`--notes`。图片授权不随对外受众自动扩大。未授权时保留判断限制，不嵌入图像。

```sh
python3 -B "$SKILL/scripts/review.py" review.json --format read --html report-v1.html
python3 -B "$SKILL/scripts/review.py" review.json --format deck --deck-template "$PUBLIC/assets/deck-template.html" --focus F2 --html briefing-v1.html
```

`PUBLIC` 指上面的公开提交在独立缓存中的只读副本。无缓存时通过 GitHub 获取指定提交下所需文件或使用下面的命令（目标为空的新临时目录，不能指向个人 Skill）：

```sh
git clone --no-checkout --filter=blob:none https://github.com/SchihHsin/report-ppt-skill.git "$PUBLIC"
git -C "$PUBLIC" switch --detach a36cbff394ce616a306777108a9ec22089a59961
```

脚本本身不联网，校验公开模板摘要后才会嵌入代码。取不到指定版本或摘要不符就说明缺什么，不能静默换版。生成的 HTML 不依赖模板目录和外网。

## 汇报取舍

先写清听众要做的决定，选最能说明问题的判断 ID。用一次或多次 `--focus` 按指定顺序讲重点，其他判断与原图不嵌入；不指定才包含全部。摘要、边界和备注也要符合所选范围。操作和截图属于同一步时一起看；方案、前提、验证方式与依据一一对应。保留限制条件，不把假设说成实测。只做定性对比时不放评分页。

适配器保留公开版模板的翻页、导航、三列缩略图总览、底部悬浮控件、全屏和页码定位。已有精调报告、原型或非任务型材料不适合记录格式时，直接按所选视觉 Skill 编排原件，不能把定制 HTML 覆盖为通用模板。

## 验收

- 从引用的每条判断反查原记录，核对产品、版本、所见、得分、限制、截图及视频时间。实操和模拟分开。原图、标注、显示范围与任务匹配。
- 查阅：桌面和手机宽度下滚动、导航定位、展开子旅程、按分数跳转、点开原图。汇报：在 1280×720 和 1440×900 核查溢出、章节、前进后退、缩略图、全屏、深链接和原图放大。过密时只取必要判断或拆分，不缩正文。
- 断网验证 HTML 可单独打开。只交付本次所需文件，记录版本、受众和业务方实际反馈。
