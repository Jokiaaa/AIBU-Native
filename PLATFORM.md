# AIBU OS 与 Codex 的使用边界

## AIBU OS 提供什么

AIBU OS 提供本地初始化程序、公司制度模板、岗位指引和核验工具。Codex 客户端、模型及服务由相应提供方提供。项目中“独立审核”指岗位分工，不代表 OpenAI 做过审核，也不保证多个对话在技术上完全隔离。

## 多对话协作

- 先确认当前设备、项目、目标对话和任务范围。只使用客户端向当前用户提供且获准用于本任务的功能。发送前核对材料的披露权限，保留必要回执，避免向其他项目披露研究数据。
- 模板中《桌面项目与会话》列出的 `list_projects`、`create_thread`、`send_message_to_thread` 等是工作指引使用的工具名。不同客户端和版本的能力可能不同。不能据此认定这些名称是公开、稳定的桌面 API。
- 工具缺失或权限不足时，保持待交接状态，按授权手动转发。不要读取客户端私有数据库、提取登录凭据、调用未公开接口或绕过确认和使用限额。
- Mac 启动器会在常用 Python 路径之外尝试 Codex 本地缓存中的 Python。若希望使用独立安装的解释器，可在安装目录直接运行 `python3 -I -X utf8 -B init.py`（Python 3.10+）。

## 商业授权与研究用途

[项目许可](LICENSE)及另行签订的商业许可仅覆盖相应权利人有权许可的项目内容。用户须另行取得所需平台权限。请勿随项目提供账号、共享凭据或转售订阅。为客户托管、代运行或自动处理输出前，请按实际产品、地区、账户方案及合同核对允许的使用方式。项目授权不能替代平台授权。

金融研究示例供研究与流程验证。使用真实数据前核实数据许可与保密要求。涉及实际资金的决定应由有相应权限和能力的人独立核验。不要将模型输出或岗位审核当作收益保证。

## Commercial scope

AIBU OS licenses cover only project materials the licensors are entitled to license. They do not grant rights to OpenAI software, models, accounts, subscriptions, services, or trademarks. Obtain separate access and check the terms applicable to your deployment before offering hosted services. Cross-chat actions depend on client capabilities and explicit user authorization.

## 官方资料

[Codex 官方仓库](https://github.com/openai/codex)与[App Server 文档](https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md)介绍了相关软件及协议。开源代码许可与托管服务使用条款适用范围不同。

请以适用于你的合同和当前官方文本为准，包括[个人使用条款](https://openai.com/policies/terms-of-use/)、[服务协议](https://openai.com/policies/services-agreement/)、[特定服务条款](https://openai.com/policies/service-terms/)、[使用政策](https://openai.com/policies/usage-policies/)和[品牌指南](https://openai.com/brand/)。这些链接供查阅，不代表项目已获得官方合规认证。
