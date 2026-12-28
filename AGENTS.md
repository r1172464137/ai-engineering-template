# {{PROJECT_NAME}} 工程协作约定

项目范围和仓库边界见 {{PROJECT_SCOPE_AND_REPOSITORIES}}。动手前先读相关实现、调用方和[修改前检查](.trellis/spec/guides/index.md)。

## 按改动规模推进

- 问答、只读检查和小改动直接完成，按影响范围验证。跳过建任务、规划和归档流程。
- 多文件或架构改动先读代码，再列出目标、受影响文件、预计改动规模和验证方案。只确认一次，获批后实施。续接沿用已确认范围，只有范围实质变化才重新确认。
- **版本归类与验收节奏**：用户提出新问题、缺陷或需求时无需指定版本号，由 AI 按“单版本主题聚焦、小步快跑”原则自动排入合适里程碑并同步维护 [docs/ROADMAP.md](docs/ROADMAP.md)（遵循 `alpha → beta → rc → stable` 四阶段轨道）。开发阶段按功能拆分为独立提交并由 L1/L2 自动化测试（静态检查、单测、仿真与容器冒烟）兜底，不在单个小项完成后频繁打扰用户实测，统一在当前版本里程碑合流后交付一次性 L3 真机验收清单。

## 设计与目录

- 界面改动先读 [DESIGN.md](DESIGN.md)。新界面按 Design-First 和跨模型视觉抽卡（Cross-Model Visual Gacha）流程，由规划模型写约束，生图模型出候选，人工选定后把决策写回契约，再实现。
- Web 用 Tailwind CSS v4、shadcn/ui 变体和 Radix 原语，清除旧全局控件样式。所有 Modal / Sheet 支持点击空白遮罩与 `Esc` 关闭（未保存表单防误触）；登录首屏隐藏 2FA，仅在后端返回挑战后切第二步，会话用 `HttpOnly + SameSite=Strict` Cookie 持久化。
- 原生桌面遵循长桥 `nsh-design-guides` 并以一键安装程序交付；桌面与移动端优先“单地址自动发现”并在界面直出自然语言诊断。
- 多端入口放 `apps/{web,desktop,android,openwrt}`。共享模块、协议、部署、测试与脚本分别放 `crates/`、`proto/`、`deploy/`、`tests/`、`tools/`。设计资料放 `docs/design/`，旧材料归入 `docs/archive/`。
- 多端项目按[预检范围](README.md#预检范围)在本地和 CI 同步启用 `--multi-app` 和适用的 `--i18n DIR`。检查顶层目录、旧目录回流、翻译键与占位符、Markdown 链接与锚点。工具、方法论、实战踩坑手册和跨 Agent Skill 同步脚本见 [awesome-workflow](https://github.com/r1172464137/awesome-workflow)。

## 分工和评审

默认由当前会话完成开发和检查。用户指定协作工具时只使用指定工具。多模型协作时遵守以下分工。

- 负责人（Lead）统一分诊、规划里程碑、制定 Wave 0 共享契约、锁定修复清单并验收。规划者（Planner）梳理需求和方案。评审者（Reviewer）独立审查冻结代码或指定差异并举证。以上角色均不改业务代码。
- 执行者（Implementation Worker）只接收范围明确的中性工程任务，完成实现和验证，报告结果与未覆盖项。不要把整篇审计报告交给执行者。
- 横向解耦模块或同一契约下的多端开发遵循[并行编排规范](.trellis/spec/guides/parallel-orchestration.md)：采用 **Wave 0 契约先行 → Wave 1 2–4 路独立 `git worktree` 隔离并行 → Wave 2 负责人审 Diff 原子合流与全量门禁**，严守热点文件防冲突红线；强前后依赖或单点小改保持串行。
- 本轮实现和验证全部结束后，才可由另一模型开启全新、零上下文的独立盲审会话（大版本改动 > 1500 行或横跨后端与多端时，阶段 1 支持按领域 2 路并行零上下文盲审，互不传阅，仍计一轮）。只提供冻结代码或快照、客观需求、验收范围和复现入口。禁止传递此前对话、旧评审、问题清单、整改历史、预期结论或引导性提示。评审者不得读取会话日志、任务日志或历史评审材料。

按[评审治理规范](.trellis/spec/guides/review-governance.md)执行。先运行 `python3 tools/preflight.py` 和项目门禁。正式问题须有完整证据且置信度 `>= 80`，统一按 P0/P1/P2 分级。由一名负责人核实后转为中性任务。每个里程碑至多一轮全量盲审和一轮增量验收。仅重大版本可手动加一次只拦 P0 的终审。

## 构建与工具链

{{TOOLCHAIN_AND_COMMANDS}}

填写工具版本、工作目录、依赖安装、格式检查、静态检查、测试和构建命令。多仓库项目列明各仓库的运行顺序与集成验证入口。

## Git 与发布授权

- 从最新 `main` 切出功能分支或发布分支（如 `feat/vX.Y.Z`）。禁止直接在 `main` 开发。
- 提交标题和正文使用英文，遵循 Conventional Commits。标题简短，格式为 `type(scope): imperative summary`，例如 `fix(parser): preserve empty fields`。复杂改动在正文说明原因和验证结果。
- 按功能保留独立、原子化的提交，严禁压缩提交历史（squash）。
- 全量门禁通过、零上下文全量盲审与增量验收两轮封板后，才可按授权执行 `git merge --no-ff` 合回 `main`。在验证过的合并提交上打标签、发 Release。
- 发行压缩包仅保留目标平台运行文件与合规许可，不夹带源码杂物。需要 GHCR 多架构镜像时，优先静态 musl + `alpine`（或 `scratch`）并以最小权限非 root 运行，按[发布清单](docs/RELEASE_CHECKLIST.md)从同一 Release 下载并校验 SHA-256，只给发布作业的内置 `GITHUB_TOKEN` 授予 `packages: write`，无需本地 PAT。
- 验证结束后报告执行命令、结果和未覆盖项，随后停止。未经用户明确指示，禁止提交、推送、打标签、发布、归档或写入工作日志。实现方案获批或 CI 通过均不授予上述权限。
