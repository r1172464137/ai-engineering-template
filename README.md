# ai-engineering-template

自用的 AI 协作项目起步模板，包含规则文件、预检脚本、CI、路线图和发布清单。不绑定特定语言或 AI 工具，适用于 Rust、Go、TypeScript、Python 和多端仓库。

仓库根目录的 [AGENTS.md](AGENTS.md) 负责项目范围、工具链、门禁和发布权限，可独立使用。跨项目的工作习惯可选用 [全局 AGENTS.md](https://github.com/r1172464137/awesome-workflow/blob/main/templates/global/AGENTS.md)，按 [安装说明](https://github.com/r1172464137/awesome-workflow#两份-agentsmd-怎么用) 单独配置。完整流程、踩坑记录和 Skill 同步脚本见 [awesome-workflow](https://github.com/r1172464137/awesome-workflow)。

## 怎么用

1. 点 **Use this template** 建仓，或直接把需要的文件拷进已有项目（保留 `.github/` 和 `.trellis/`，已有项目保留自己的 `LICENSE`）。
2. 打开 [AGENTS.md](AGENTS.md)，替换 `{{PROJECT_NAME}}`、`{{PROJECT_SCOPE_AND_REPOSITORIES}}` 和 `{{TOOLCHAIN_AND_COMMANDS}}`。
3. 打开 [.github/workflows/ci.yml](.github/workflows/ci.yml)，取消对应语言作业的注释并填入版本和命令。
4. 按需填写 [docs/ROADMAP.md](docs/ROADMAP.md)、[docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) 和 [SECURITY.md](SECURITY.md)，把本页和 [CHANGELOG.md](CHANGELOG.md) 改成项目自己的内容。
5. 跑一遍本地预检（只需 Python 3.10+，无第三方依赖）：

```sh
python3 tools/preflight.py
```

## 基本约定

细节都在对应文件里，这里只列主线：

- **分支与版本**：从 `main` 切 `feat/vX.Y.Z` 开发，按功能留英文 Conventional Commits，不 squash。版本按 `alpha → beta → rc → stable` 推进，需求直接丢进 [docs/ROADMAP.md](docs/ROADMAP.md) 按主题排期。
- **并行开发**：解耦模块或同契约多端任务走 `Wave 0 契约 → Wave 1 独立 worktree 并行 → Wave 2 合流`，细节见 [parallel-orchestration.md](.trellis/spec/guides/parallel-orchestration.md)。
- **测试与盲审**：平时靠 L1/L2 自动化测试（预检、Lint、单测、仿真、容器冒烟）兜底；里程碑合流后开零上下文新会话独立盲审（`confidence >= 80`、限两轮，大版本可按领域双路并审），再按 [RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) 做一次真机验收。见 [review-governance.md](.trellis/spec/guides/review-governance.md)。
- **界面**：先在 [DESIGN.md](DESIGN.md) 定好布局和组件约束再写代码，Web 与原生桌面分开验收。

## 多端项目目录

多端仓库建议按下面的目录放，不需要的目录不用建：

```text
apps/{web,desktop,android,openwrt}   各端入口、界面和打包配置
crates/  proto/                      共享模块、跨端协议
deploy/  tests/  tools/              部署、跨端测试、脚本
docs/design/  docs/archive/          设计稿与历史归档
```

多端项目在本地和 CI 跑同样的预检参数（下面以 `apps/web/src/locales/` 存放多语言 JSON 为例）：

```sh
python3 tools/preflight.py --multi-app --i18n apps/web/src/locales
```

## 预检范围

`tools/preflight.py` 默认检查根目录的 `README.md` 和 `LICENSE`（或 `LICENSE.*`），并扫描根目录文档、`docs/`、`.trellis/spec/` 里所有 Markdown 的本地链接、图片和[标题锚点](#预检范围)（跳过代码块和外链）。有断链会按 `文件:行号` 报错并返回非零退出码。

| 参数 | 作用 |
| --- | --- |
| `--root DIR` | 指定项目根目录，默认取脚本所在仓库 |
| `--paths ...` | 替换默认扫描的 Markdown 路径（根文件和快照检查仍执行） |
| `--multi-app` | 检查顶层目录白名单，发现旧 `web/`、`desktop/`、`android/`、`openwrt/` 回流时报错提示 |
| `--i18n DIR` | 对比目录下各 `*.json` 的嵌套键路径以及 `{name}` / `{{name}}` 占位符是否一致 |
| `--require-notice` | 要求根目录存在 `NOTICE` / `NOTICE.*` / `THIRD_PARTY_NOTICES*` |
| `--skip-license` / `--skip-notice` | 跳过对应的许可或声明检查 |
| `--snapshot DIR` | 核对送审或发行快照是否缺少 `README.md`、许可、声明及 `docs/` 下文件 |

## 目录文件

| 路径 | 说明 |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Agent 协作边界、分工、工具链和提交/发布授权 |
| [DESIGN.md](DESIGN.md) | Web 和原生桌面界面约束 |
| [.trellis/spec/guides/index.md](.trellis/spec/guides/index.md) | 修改前检查和常见坑速查 |
| [.trellis/spec/guides/parallel-orchestration.md](.trellis/spec/guides/parallel-orchestration.md) | Worktree 并行拆单、热点文件保护和 `sccache` 缓存约定 |
| [.trellis/spec/guides/review-governance.md](.trellis/spec/guides/review-governance.md) | 缺陷分级、置信度门槛、盲审模板和轮次上限 |
| [docs/ROADMAP.md](docs/ROADMAP.md) | 版本轨道和里程碑规划模板 |
| [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) | 发布前验收清单和可选 GHCR 多架构镜像作业 |
| [tools/preflight.py](tools/preflight.py) | 零依赖 Python 预检脚本 |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | 预检 + 敏感凭据扫描 CI |
| [CHANGELOG.md](CHANGELOG.md) / [SECURITY.md](SECURITY.md) / [LICENSE](LICENSE) | 变更记录、安全反馈说明和 MIT 许可 |
