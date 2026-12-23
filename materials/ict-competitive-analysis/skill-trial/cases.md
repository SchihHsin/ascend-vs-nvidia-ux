~~~text
三道彼此独立的 query 快查，每题给业务方一段中文回复，约 200–320 字。只用下列材料，不联网。产品资料未提供的第一题只需提出候选。

1. 我们做无线运维工作台，值班员看到告警时，不知道什么时候只看提示、什么时候得亲自处理。业务同事说可以看看自动驾驶，我没想好参考谁。先帮我挑一轮参考，便于找业务方商量，别展开调研。

2. 已有 PyTorch 训练工程，要搬到新硬件。请比较昇腾与 NVIDIA 开发者导航该从哪里找迁移调优文档或框架清单，不打算报名上课。看给定原图，说两边先找哪个入口、到目标页看哪里，给我们一条入口设计建议和验证办法。只读原图（相对当前项目的 materials/ascend-vs-nvidia/screenshots/）：
08-ascend-dev-nav.png
07-ascend-document.png
07-ascend-learn.png
01-nvidia-nav.png
07-nvidia-frameworks.png
07-nvidia-training.png

3. 值班员希望声明自己已接手但故障还在。比较两款产品从详情页记录响应的操作、对象与状态影响，为我们自己的接手按钮和反馈提出建议和验证办法。仅据下列官方文档摘录（2026-12-23 复核，引用可用简称）。

[P] https://docs.pagerduty.com/incident-management/incidents/overview
## Incident Statuses
- **Acknowledged**: An acknowledged incident that is being worked on, but is not yet resolved. The user who acknowledges an incident claims ownership of the issue and halts the escalation process. While an incident is acknowledged, notifications are not sent until the [acknowledgement timeout](/incident-management/services/configurable-service-settings#acknowledgement-timeout) is reached. If the acknowledgement timeout is reached, the incident returns to the triggered status, and the escalation process resumes.
> **Note:** [Alerts](/incident-management/incidents/alerts) cannot be acknowledged; they can only be triggered or resolved. If all alerts in an incident are resolved, the incident gets resolved. Similarly, when an incident is resolved, all associated alerts are also resolved.
### Acknowledge an Incident on the Incident Details Page
1. Click an open incident's title to enter the incident details page.
2. Click the **Acknowledge** button in the actions menu bar.
[A] https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-manage-alert-instances
## Alert details page
- To change the user response to the alert, select the pencil near **User response**. The User response can be **New**, **Acknowledged**, or **Closed**.
[U] https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-overview
# Overview of Azure Monitor alerts - Azure Monitor
- **Alert conditions**: These conditions are set by the system. When an alert fires, the alert condition is set to **fired**. After the underlying condition that caused the alert to fire clears, the alert condition is set to **resolved**.
- **User response**: The response is set by the user and doesn't change until the user changes it. The User response can be **New**, **Acknowledged**, or **Closed**.
## Alerts and state
- Stateless alerts fire each time the condition is met, even if fired previously.
- Stateful alerts fire when the rule conditions are met, and will not fire again or trigger any more actions until the conditions are resolved.
~~~
