# AIBU Native · 用 Codex 初始化自己的公司

Windows 和 macOS 的本地协作模板。七个部门负责管理、统筹、数据、研究、决策、工程与独立审核。管理中心另设维护岗。安装包不携带其他公司的任务、账号、历史数据和授权。

## 第一次使用

1. 在 GitHub 选择 **Code → Download ZIP**，完整解压到有写入权限的本地目录。Windows 推荐短路径。保留 template.zip 原样，初始化器会自动校验和解包。
2. 准备可用的 Codex 和 [Python 3.10 或更新版本](https://www.python.org/downloads/)，推荐 3.12。初始化只使用标准库，无需 API 密钥。Windows 安装时启用 Python 启动器或加入 PATH。
3. 在 Codex 打开解压后的目录，发送下方示例，换成自己的名称和目标。也可以直接双击 Start-Windows.cmd 或 Start-Mac.command，按提示填写。macOS 解压后如不能双击，请使用下面的终端命令。

> 帮我初始化公司，名称是远山研究室，目标是用已有的本地资料编写行业周报，目录代号是 yuanshan。

在解压后的目录打开终端也可以启动。

~~~sh
# macOS
python3 -I -X utf8 -B init.py
# Windows
py -3 -I -X utf8 -B init.py
~~~

4. 成功后在 Codex **单独打开 Company-yuanshan**（实际目录以输出为准），新建管理对话，发送「以管理调度中心身份只读核对 000，列出我的下一步」。初次显示“首次待核”属正常。核对设置并明确授权后再继续。

## 从第一项任务到验收

管理会话核对 000 后，可发送「请只在本公司目录创建第一项离线任务，使用两行虚构数字 12 和 18 验证合计。准备执行和复核交接单，不联网，不代签」。执行岗应交付 30 和计算依据。另开独立审核会话核对同版输入，确认没有参与执行，写回实际复核结果。管理岗按收件、签收、双表检查和收尾规则更新台账。若不能隔离，保持待复核。

- **启动各岗**　查看生成目录中的 02_Departments/management/initialization_prompts.md，按需复制对应段落到单独会话。会话创建和权限取决于实际客户端。默认用案卷内 handoff.md 人工交接，核实回执后本地登记。角色文件不提供操作系统级访问隔离。
- **管理**　先读 AGENTS.md、COMPANY.md 及治理文件。05_Operations/README.md 为唯一台账。异常表和维护需求表由管理岗按版本交接维护岗。研究包含基础和高级两岗。流程库位于 02_Departments/coordination/workflows。
- **边界**　模板沿用研究型公司的规则。通用业务按适用部分办理。模型由用户在 Codex 选择。外部数据、调度、付费、资产登记与实验登记默认关闭。无自动交易或后台常驻进程。使用 Codex 本身仍受账户及用量限制。

在生成的公司根目录运行以下命令，Windows 将 python3 换成 py -3。

~~~sh
python3 -B company.py check
python3 -B company.py search 交叉核验
python3 -B company.py new "编制行业周报"
~~~

check 仅预览，不会代替正式检查、派工或结案。new 由管理岗串行执行，只建档。多家公司使用不同代号。重新打开已有公司无需再初始化。生成目录默认忽略 Git 新增内容，仍请单独安全备份，勿上传个人信息或密钥。

## 测试安装包

在安装包根目录执行 python3 -I -X utf8 -B test_native.py（Windows 使用 py -3）。测试在临时目录中创建样例，不触碰已有公司。程序无第三方库依赖。template.zip 内含可读源码、岗位文件及空白业务表。修改模板后需重新构建并同步 init.py 中的 SHA-256。
