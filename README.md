# AI 辅助工程与评审治理模板

把能自动判断的事交给 CI，把需要独立判断的事交给评审。适用于 Rust、Go、TypeScript、Python 和多仓库项目，无需安装特定的 AI 工具或 Trellis。

配套的 [awesome-workflow](https://github.com/r1172464137/awesome-workflow) 收录了实用工具、五阶段方法论手册、[真实工程踩坑与社区实践手册](https://github.com/r1172464137/awesome-workflow/blob/main/docs/pitfalls-playbook.md)、设计参考和跨 Agent 的 Skill 同步脚本。

## 三分钟接入

1. 用 GitHub 的 **Use this template** 创建仓库，或复制[文件导航](#文件导航)中的文件，保留隐藏目录，跳过 `.git/`。已有项目先合并同名文件，保留项目自己的许可和署名。
2. 在 [AGENTS.md](AGENTS.md) 填好项目范围和 `{{TOOLCHAIN_AND_COMMANDS}}`。在 [ci.yml](.github/workflows/ci.yml) 启用对应语言的作业，替换 `{{...}}`，删掉不用的示例。多仓库项目逐仓运行 CI，评审时列出每个仓库的冻结版本。
3. 在 [docs/ROADMAP.md](docs/ROADMAP.md) 填写当前里程碑主题，在[发布清单](docs/RELEASE_CHECKLIST.md)填好目标环境、产物与冒烟命令，确认[安全报告渠道](SECURITY.md)可用。将本页和[变更记录](CHANGELOG.md)改成项目内容。
4. 在仓库根目录用 Python 3.10+ 运行预检。看到 `PASS` 后，再运行项目的格式检查、静态检查、测试和构建。

```sh
python3 tools/preflight.py
```

## 版本轨道、分支与设计

- **四阶段版本轨道与自动分诊**：遵循 `alpha → beta → rc → stable`。维护者只需持续提出问题与需求，由 AI 按“单版本主题聚焦、小步快跑”自动归类至 [docs/ROADMAP.md](docs/ROADMAP.md)。
- **分支规范**：从最新 `main` 切出功能分支或发布分支（如 `feat/vX.Y.Z`），禁止直接在 `main` 开发。按功能保留原子化的英文 Conventional Commits。
- **设计前置（Design-First）**：规划模型写任务、真实字段和约束，生图模型按同一提示词给出候选图，人工比较后把决定写入 [DESIGN.md](DESIGN.md)（跨模型视觉抽卡 Cross-Model Visual Gacha）。Web 控制台使用 Tailwind CSS v4、shadcn/ui 变体和 Radix 交互，清除旧全局控件样式。原生桌面按长桥 `nsh-design-guides` 单独设计。

## 里程碑验收（L1 / L2 / L3 分级）

- **开发期 L1/L2 自动兜底**：每个功能提交在本地和 CI 运行相同的门禁、单测、仿真集成与容器冒烟，不在单个小项完成后反复打扰维护者人工实测。
- **零上下文独立盲审**：门禁通过后冻结代码和复现环境，让另一模型在空白会话里独立评审。置信度 `>= 80` 且证据完整的问题进入正式分级（P0 阻断发布，P1 阻断试用和 Beta，P2 公开已知限制或排入待办），由一名负责人核实并锁定修复范围。每个里程碑默认限「全量盲审 + 增量验收」两轮（重大版本可手动加一次只拦 P0 的终审），详见[评审流程和可复制提示词](.trellis/spec/guides/review-governance.md#盲审提示词)。
- **版本合流一次性 L3 验收与发布**：里程碑合流封板后，由维护者按[发布清单](docs/RELEASE_CHECKLIST.md)做一次真机验收；获授权后用 `git merge --no-ff` 合回 `main`，在合并提交打标签并发布 Release。需要多架构镜像时，按[发布清单](docs/RELEASE_CHECKLIST.md#可选的-ghcr-发布作业)用 GitHub Actions 下载并逐包校验 Release 归档的 SHA-256，再用内置 `GITHUB_TOKEN` 推送 GHCR，无需本地 PAT。

## 多端项目目录

| 路径 | 用途 |
| --- | --- |
| `apps/{web,desktop,android,openwrt}` | 各端入口、界面和打包配置 |
| `crates/`、`proto/` | 共享 Rust 模块、跨端协议 |
| `deploy/`、`tests/`、`tools/` | 部署、跨端测试、工程脚本 |
| `docs/design/`、`docs/archive/` | 当前设计依据、历史归档 |

按需建立目录。多端项目在本地和 [CI](.github/workflows/ci.yml) 启用相同的参数。以下示例假定每种语言对应 `apps/web/src/locales/` 下的一个 JSON 文件。

```sh
python3 tools/preflight.py --multi-app --i18n apps/web/src/locales
```

## 预检范围

默认检查根目录的 `README.md` 和 `LICENSE` 或 `LICENSE.*`。扫描根目录的 `README.md`、`AGENTS.md`、`DESIGN.md`、`CHANGELOG.md`、`SECURITY.md` 以及 `docs/`、`.trellis/spec/` 下的 Markdown，检查本地链接、图片和[标题锚点](#预检范围)。跳过代码围栏和外部网址。断链按 `文件:行号` 报告。检查失败返回非零退出码。

| 参数 | 用途 |
| --- | --- |
| `--root DIR` | 指定项目根目录，默认取脚本所在仓库。相对路径以该根目录为准。 |
| `--paths README.md docs AGENTS.md` | 用指定文件或目录替换默认扫描范围。根文件与快照检查仍执行。 |
| `--multi-app` | 检查顶层目录白名单，允许上表目录和脚本列明的工具及构建目录。旧 `web/`、`desktop/`、`android/`、`openwrt/` 回流时提示迁入 `apps/`。 |
| `--i18n DIR` | 比对目录内至少两个 `*.json`，以文件名排序后的第一份为基准。按嵌套对象的完整键路径检查缺键、多键和字符串中的 `{name}`、`{{name}}` 占位符。允许调序，名称、写法和次数须一致。 |
| `--require-notice` | 项目需要随附第三方声明时启用。根目录须有 `NOTICE`、`NOTICE.*` 或 `THIRD_PARTY_NOTICES*`。 |
| `--skip-license` / `--skip-notice` | 分别跳过许可或声明检查，包括快照比对。默认不要求新增声明文件。 |
| `--snapshot DIR` | 按相对路径核对快照中的 `README.md`、已有的 `CHANGELOG.md`、`SECURITY.md`、许可、声明和 `docs/` 下全部文件。只检查是否齐全，内容校验见发布清单。 |

## 文件导航

| 路径 | 用途 |
| --- | --- |
| [README.md](README.md) | 接入步骤和预检选项 |
| [AGENTS.md](AGENTS.md) | AI 工作边界、版本分诊、工具链和人工授权 |
| [DESIGN.md](DESIGN.md) | Web 和原生桌面的设计契约与验收清单 |
| [docs/ROADMAP.md](docs/ROADMAP.md) | 四阶段版本轨道与单主题里程碑规划模板 |
| [.trellis/spec/guides/index.md](.trellis/spec/guides/index.md) | 修改前检查与高频防踩坑红线 |
| [.trellis/spec/guides/review-governance.md](.trellis/spec/guides/review-governance.md) | 分级、举证、盲审和验收规则 |
| [tools/preflight.py](tools/preflight.py) | 仅依赖 Python 标准库的预检 |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | 推送和拉取请求的 CI 门禁 |
| [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) | L1/L2/L3 发布签核和已知问题披露 |
| [CHANGELOG.md](CHANGELOG.md) | 面向使用者的变更记录 |
| [SECURITY.md](SECURITY.md) | 私下报告安全问题的渠道 |
| [LICENSE](LICENSE) | 模板本身的 MIT 许可 |
| [.gitignore](.gitignore) | 排除本地配置、缓存和构建产物 |
