**English** · [简体中文](README.zh-CN.md)

# AIBU OS 3.0 Beta

**AI Business Operating System**

**I built an AI company in Codex with its own management, departments, and independent auditors.**

AIBU OS uses **organizational rules to set limits on AI autonomy**. You set the goals and permissions. The AI Management Center assigns tasks, and each team chooses how to work within those limits. Independent reviewers check key calculations and look for counterexamples before you accept the results.

![The human CEO authorizes the AI Management Center to coordinate six teams: Data Management, Research, Engineering, Coordination, Decision Making, Independent Audit](docs/organization.svg)

**For example**, when Research submits a backtest, you can ask in the main chat, “Was the annual report public on the trade date?” The data team checks the publication date. Independent reviewers verify it against the original filing. You can trace the result back to the source, see who checked it, and follow up on open questions.

AIBU OS is an independent framework for the Codex desktop app. The Management Center can delegate work across chats when the client supports it and you explicitly authorize it. Otherwise, you can relay messages manually.

**Independent project.** AIBU OS is not affiliated with, sponsored by, or endorsed by OpenAI. You need your own authorized access to Codex and must follow the applicable terms. The project license includes no OpenAI services or subscriptions. See [platform and licensing boundaries](PLATFORM.md).

**This project is still in beta. Help improve it.** Did a handoff lose important context? Did an error slip through review? Did you get stuck during setup? Share a redacted example in GitHub Issues. For code, tests, or documentation changes, see the [contribution guide](CONTRIBUTING.md).

**License.** Personal, noncommercial study, research, and testing are free. For organizational deployment, commercial use, or redistribution, review the [license](LICENSE) and obtain the required permission. Contact [Jokiaaa](https://github.com/Jokiaaa) for commercial licensing.

[Copyright](COPYRIGHT.md) · [Brand guidelines](TRADEMARK.md) · [Third-party notices](NOTICE)

## Why I built an AI financial research firm

Financial research is the first application of AIBU OS. AI agents can propose hypotheses, check data with Python, train models with LightGBM, and decide what to investigate next.

When real money is at stake, a small mistake can change the outcome. Imagine a company publishes its annual report in April. A backtest that uses that report to pick stocks in January has already looked into the future, even if every calculation is correct.

An agent working independently can carry one unchecked assumption all the way to a final recommendation. That risk led me to build AIBU OS around a principle I call **bounded autonomy**.

> Give AI room to explore within clear rules for what it may do and what it must verify.

The Management Center defines the research question and scope of work. The data team verifies sources and when information became available. Researchers record their assumptions, methods, and each experiment. Independent reviewers repeat key calculations and look for counterexamples. When evidence is missing, the Management Center requests it and arranges another review.

Agents can choose tools, explore methods, and question assumptions within their authority. They must flag gaps, stay within their permissions, and keep unverified conclusions out of decisions.

## How it works

> Build your AI company. Govern its intelligence.

Each Codex project maps to a local folder. The Management Center keeps work tied to its original case and chooses whether to reuse a chat or open a new one. Python handles setup, project registration checks, and local utilities. AIBU OS requires no separate scheduling service, model API key configuration, or third-party Python packages.

## 1. Create your company

Download the ZIP for this branch and extract it into a new writable folder. Use a short path on Windows. Keep `template.zip` intact. You need [Python 3.10+](https://www.python.org/downloads/) and the Codex desktop app. Never initialize inside an existing company or overwrite one.

The setup prompts and company templates are in Chinese. To skip the interactive prompts, run this example from the extracted folder. On Windows, replace `python3` with `py -3`.

~~~sh
python3 -I -X utf8 -B init.py --name "Star Studio" --goal "Organize local files and prepare an industry brief" --slug star
~~~

Alternatively, double-click `Start-Windows.cmd` on Windows or run `bash Start-Mac.command` on macOS. The prompts ask for a company name, main goal, and folder identifier, in that order. You can also open the installation folder in Codex and send this message.

~~~text
Initialize a company named Star Studio. Its main goal is to organize local files and prepare an industry brief. Use star as the folder identifier. List the seven project paths when done.
~~~

Customize the example as needed. The identifier `star` creates `Company-star`. Setup only creates files and needs no credentials. Open that company directly on future visits.

## 2. Add the seven projects

Create a sidebar section in Codex named Star Studio. Add each folder below as a local project. Trust only folders you have checked. Choose the **Company-star root** as the main project so the Management Center can access policies, records, and departments.

~~~text
Star Studio
├─ Company-star  (main project)
│  └─ Management Center  (your main chat)
├─ engineering   Company-star/02_Departments/engineering
├─ audit         Company-star/02_Departments/audit
├─ research      Company-star/02_Departments/research
├─ data          Company-star/02_Departments/data
├─ coordination  Company-star/02_Departments/coordination
└─ decision      Company-star/02_Departments/decision
~~~

Maintenance uses a separate chat in the main project. Sidebar sections are optional. You can verify projects by path without them. Department chats can wait until needed. If your client merges nested folders or cannot keep projects separate, the Management Center should report the gap and avoid guessing by name.

## 3. Start the Management Center and register projects

### Start the main chat manually

Select `Company-star` in Codex. Avoid the installation folder and the `02_Departments/management` subfolder. Create a chat called **Management Center** or reuse the company's existing management chat. Only one should be active.

Send the entire message below and wait for a reply. Keep the Chinese opening phrase and filenames as written.

~~~text
开始管理 AIBU。Act as this company's Management Center. Perform read-only startup checks.
Read AGENTS.md, COMPANY.md, DECISIONS.md and the five governance files under 01_Governance.
Then read AGENTS.md, role.md, rules.md, 负责人引导.md and 桌面项目与会话.md under 02_Departments/management.
Check startup record 000 and the single ledger at 05_Operations/README.md. Run read-only checks and reconcile pending work before reassigning anything.
Report your role, company name, main goal, files actually read, available desktop tools, permissions, isolation limits, open issues and next step.
Do not write files, create chats, send tasks or sign for anyone this turn.
~~~

Verify the role, company, goal, and check of record 000. If anything is wrong or unreadable, check the project folder before proceeding.

### Register projects in the same chat

~~~text
Follow 桌面项目与会话.md to verify the company root and six department projects on this device. I authorize only local registration of verified projects for this company. Match by path and project ID, never by name alone. List registered, missing and conflicting projects and the next step. Do not create department chats, send tasks or modify other projects this turn.
~~~

Check the results for all seven projects. Add missing ones and repeat the check in the same chat. A registered department may have no chats yet.

When assigning work, specify which departments may receive messages and whether new chats are allowed. The Management Center should reuse suitable chats. For new chats, it sends the role prompt from `02_Departments/management/initialization_prompts.md` and verifies the reply before assigning work. Check the target project before confirming any client prompt. If a tool is unavailable, request a complete message to forward manually.

## 4. Assign work from the main chat

Try a small exercise with fictional data.

~~~text
Prepare an internal brief using only Data, Research and Independent Audit. The two fictional revenue entries are CNY 12 and CNY 18. Verify units, show the calculation and give a one-line conclusion for my acceptance after review.
I authorize internal case creation and archiving, task and correction messages to verified chats in these departments, and creation and verification of separate chats in the corresponding projects if needed. Use local text only. Do not go online or sign for anyone else.
~~~

Expect **CNY 30**. Check the actual chats, `05_Operations/README.md`, case receipts, and review findings. Ask for pending items if receipts are missing. If a required review conflicts with the department limits, keep the case pending.

| Goal | Message to the Management Center |
|---|---|
| Continue | Check the original brief. I authorize a follow-up in the existing Research chat to add data sources. Do not open a new chat. |
| Take over | I am taking over the brief. Pause further delegation and list messages in transit. |
| Hand back | I clarified the definitions with Research. Resume under the original authorization after checking the latest exchange. |
| Review delivery | Show the deliverable, original independent review, open issues, and actual file locations. |

You can speak directly to department chats. For an immediate stop, interrupt the relevant chat and notify the main chat. There is no background listener. The Management Center reconciles work when active or reawakened. Creating chats and sending messages depend on client support and explicit permission. Verify delivery with receipts.

## Privacy, recovery, and self-tests

- Keep `.local-projects.json`, registries, case files, and chats private. If authorized to distribute the package, share only the original installer. Sidebar groups provide no operating-system isolation. The selected model service may receive content it processes.
- Before changing devices, securely back up the generated company folder. Add projects again, verify paths and device, and explicitly authorize rebinding. File backups cannot restore client chats. Check the last receipt before resuming old work.
- Run `python3 -I -X utf8 -B test_native.py` in the extracted folder. On Windows, replace `python3` with `py -3`. Tests use temporary companies and send no desktop messages. The Windows launcher has not been verified on a physical Windows desktop. Test cross-project chat creation, delivery, and continuation in your own test company.
