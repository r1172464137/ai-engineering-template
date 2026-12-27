# AI 辅助工程与评审治理模板

把能自动判断的事交给 CI，把需要独立判断的事交给评审。适用于 Rust、Go、TypeScript、Python 和多仓库项目，无需安装特定的 AI 工具或 Trellis。

## 三分钟接入

1. 用 GitHub 的 **Use this template** 创建仓库，或复制[文件导航](#文件导航)中的文件，保留隐藏目录，跳过 `.git/`。已有项目先合并同名文件，保留项目自己的许可和署名。
2. 在 [AGENTS.md](AGENTS.md) 填好项目范围和 `{{TOOLCHAIN_AND_COMMANDS}}`。在 [ci.yml](.github/workflows/ci.yml) 启用对应语言的作业，替换 `{{...}}`，删掉不用的示例。多仓库项目逐仓运行 CI，评审时列出每个仓库的冻结版本。
3. 在[发布清单](docs/RELEASE_CHECKLIST.md)填好目标环境、产物与冒烟命令，确认[安全报告渠道](SECURITY.md)可用。将本页和[变更记录](CHANGELOG.md)改成项目内容。
4. 在仓库根目录用 Python 3.10+ 运行预检。看到 `PASS` 后，再运行项目的格式检查、静态检查、测试和构建。

```sh
python3 tools/preflight.py
```

## 里程碑验收

- **先过确定性门禁。** 本地和 CI 运行相同命令。通过后冻结代码和复现环境，再让另一模型在空白会话里独立评审，减少共同盲点。
- **统一判断。** 置信度 `>= 80` 且证据完整的问题才进入正式分级。P0 阻断发布，P1 阻断试用和 Beta，P2 公开已知限制或排入待办。由一名负责人核实并锁定修复范围。
- **通常只评两轮。** 第一轮全量盲审，第二轮只验收修复和相关回归。重大版本可手动加一次只拦 P0 的终审。详见[评审流程和可复制提示词](.trellis/spec/guides/review-governance.md#盲审提示词)。

## 预检范围

默认检查根目录的 `README.md` 和 `LICENSE` 或 `LICENSE.*`。扫描根目录的 `README.md`、`CHANGELOG.md`、`SECURITY.md` 以及 `docs/`、`.trellis/spec/` 下的 Markdown，检查本地链接、图片和[标题锚点](#预检范围)。跳过代码围栏和外部网址。失败时输出 `文件:行号` 并返回非零退出码。

| 参数 | 用途 |
| --- | --- |
| `--root DIR` | 指定项目根目录，默认取脚本所在仓库。相对路径以该根目录为准。 |
| `--paths README.md docs AGENTS.md` | 用指定文件或目录替换默认扫描范围。根文件与快照检查仍执行。 |
| `--require-notice` | 项目需要随附第三方声明时启用。根目录须有 `NOTICE`、`NOTICE.*` 或 `THIRD_PARTY_NOTICES*`。 |
| `--skip-license` / `--skip-notice` | 分别跳过许可或声明检查，包括快照比对。默认不要求新增声明文件。 |
| `--snapshot DIR` | 按相对路径核对快照中的根文档、许可、已有声明和 `docs/` 下全部文件。只检查是否齐全，内容校验见发布清单。 |

## 文件导航

| 路径 | 用途 |
| --- | --- |
| [README.md](README.md) | 接入步骤和预检选项 |
| [AGENTS.md](AGENTS.md) | AI 工作边界、工具链和人工授权 |
| [.trellis/spec/guides/index.md](.trellis/spec/guides/index.md) | 改动前的检查入口 |
| [.trellis/spec/guides/review-governance.md](.trellis/spec/guides/review-governance.md) | 分级、举证、盲审和验收规则 |
| [tools/preflight.py](tools/preflight.py) | 仅依赖 Python 标准库的预检 |
| [.github/workflows/ci.yml](.github/workflows/ci.yml) | 推送和拉取请求的 CI 门禁 |
| [docs/RELEASE_CHECKLIST.md](docs/RELEASE_CHECKLIST.md) | 发布签核和已知问题披露 |
| [CHANGELOG.md](CHANGELOG.md) | 面向使用者的变更记录 |
| [SECURITY.md](SECURITY.md) | 私下报告安全问题的渠道 |
| [LICENSE](LICENSE) | 模板本身的 MIT 许可 |
| [.gitignore](.gitignore) | 排除本地配置、缓存和构建产物 |
