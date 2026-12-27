# 发布签核清单

版本 `{{VERSION}}` · 阶段 `alpha / beta / rc / stable` · 冻结版本或多仓库清单 `{{REVISION}}` · 负责人 `{{OWNER}}`

## L1 / L2 自动门禁与评审（开发期兜底）

- [ ] **版本与分支**　确认版本号符合 `alpha → beta → rc → stable` 轨道且目标范围与 [ROADMAP.md](ROADMAP.md) 对齐。从最新 `main` 切出功能或发布分支（如 `feat/vX.Y.Z`），禁止直接在 `main` 开发，保留按功能拆分的英文 Conventional Commits。
- [ ] **设计**　涉及界面时，按 [DESIGN.md](../DESIGN.md) 核对 Design-First 和跨模型视觉抽卡（Cross-Model Visual Gacha）的选定方案，用实际数据分别验收 Web 和原生桌面。设计依据见 `docs/design/`，旧稿归入 `docs/archive/`。
- [ ] **目录与翻译**　多端项目确认各端在 `apps/` 下，顶层目录符合[约定](../README.md#多端项目目录)。本地与 CI 使用相同的 `--multi-app` 和适用的 `--i18n DIR`，检查旧目录回流、翻译键和占位符差异、文档断链。
- [ ] **L1/L2 门禁**　在冻结版本运行 `python3 tools/preflight.py`、格式检查、静态检查、单元测试、仿真集成测试和构建，确认 CI 通过并附上结果。
- [ ] **独立盲审**　按[评审规范](../.trellis/spec/guides/review-governance.md)完成第一轮零上下文全量盲审和单人分诊。第二轮只做增量验收。锁定的 P0/P1 已复测关闭，修复差异和回归用例已验收。若手动启用重大版本终审，确认无新增阻断 P0。
- [ ] **合并**　全量门禁通过并完成两轮封板后，获授权再从 `main` 执行 `git merge --no-ff feat/vX.Y.Z`。核对合并结果、提交号与 CI，若有额外差异，先复验受影响部分。

## L3 一次性真机验收与发布（每版本合流后执行 1 次）

- [ ] **许可、声明与发行包瘦身**　核对许可、第三方清单和实际随包文件（需要声明时加 `--require-notice`）。确认终端发行包只包含运行必需文件和合规许可，未夹带仓库 `docs/`、`apps/`、`tools/`、`Cargo.lock` 等开发杂物；如需文档快照校验再用 `--snapshot <解包目录>` 核对。
- [ ] **产物与摘要**　核对 `{{ARTIFACTS}}` 的版本、平台与文件名。生成 SHA-256 清单，重新读取待分发文件，逐个比对摘要（`sha256sum -c SHA256SUMS` 或 PowerShell `Get-FileHash -Algorithm SHA256`）。
- [ ] **真实环境与首次上手体检**　在 `{{TARGET_ENVIRONMENTS}}` 安装待分发产物并运行 `{{SMOKE_COMMANDS}}`，覆盖：
  - 最小权限容器（`read_only: true`、`cap_drop: [ALL]`、非 root UID）初始化与重启持久化；
  - 真实反代 / 公网 NAT 下的登录刷新持久化（Cookie）、弹层交互与连接/断开闭环；
  - 桌面安装器（无黑框、依赖齐备）或移动端正式签名包覆盖安装，以及首次上手路径体检；
  - 发现的新槽点直接交给总控自动排入后续 [ROADMAP.md](ROADMAP.md)，不打断当前封板（P0 阻断除外）。
- [ ] **披露与签核**　核对[变更记录](../CHANGELOG.md)，填写下方已知问题和未覆盖范围。报告结论，等待用户明确授权发布。
- [ ] **发布**　获明确授权后，从上述 `main` 合并提交打标签，核对标签指向。把归档与 `SHA256SUMS` 一起发布到同一 GitHub Release。发布镜像时核对 GHCR 的版本标签、平台清单和摘要。

## 可选的 GHCR 发布作业

以下示例适用于静态二进制 `app` 的项目（按需替换为静态 musl + `alpine` 基底以包含 `ca-certificates` 与 `tzdata`，或纯静态 `scratch`）。归档名采用 `app-linux-amd64.tar.gz` 和 `app-linux-arm64.tar.gz`，`SHA256SUMS` 由 `sha256sum app-linux-*.tar.gz` 生成。例中版本标签形如 `v1.2.3`。

```yaml
name: GHCR
on:
  release:
    types: [published]

jobs:
  publish:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    env:
      TAG: ${{ github.event.release.tag_name }}
      GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    steps:
      - name: 下载并校验同一版本的发行包
        shell: bash
        run: |
          set -euo pipefail
          gh release download "$TAG" --repo "$GITHUB_REPOSITORY" \
            -p SHA256SUMS -p app-linux-amd64.tar.gz -p app-linux-arm64.tar.gz
          for arch in amd64 arm64; do
            file="app-linux-$arch.tar.gz"
            awk -v file="$file" '$2 == file { print }' SHA256SUMS | sha256sum --check --strict -
            mkdir -p "image/$arch"
            tar -xzf "$file" -C "image/$arch" app
          done
      - name: 构建、推送并核对多架构镜像
        shell: bash
        run: |
          set -euo pipefail
          image="ghcr.io/${GITHUB_REPOSITORY,,}:$TAG"
          echo "$GH_TOKEN" | docker login ghcr.io -u "$GITHUB_ACTOR" --password-stdin
          docker buildx create --use --driver docker-container
          docker buildx build --platform linux/amd64,linux/arm64 --push -t "$image" -f - image <<'DOCKERFILE'
          FROM scratch
          ARG TARGETARCH
          COPY --chmod=755 ${TARGETARCH}/app /app
          USER 65532:65532
          ENTRYPOINT ["/app"]
          DOCKERFILE
          docker buildx imagetools inspect "$image"
```

缺少任一归档、摘要或校验不符时，发布作业停止。只给该作业授予 [GHCR 写权限](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images)，使用内置 `GITHUB_TOKEN`，无需在本地保存 `write:packages` PAT。核对输出包含 `linux/amd64` 与 `linux/arm64`。若用 `GITHUB_TOKEN` 创建 Release，[发布事件不会启动另一条工作流](https://docs.github.com/en/actions/concepts/security/github_token)。在同一工作流中用 `needs` 串联发布和镜像作业，将 `TAG` 改为发布作业输出的标签。

## Known Issues

每项复制一行，无已知问题时写“无”。

| 问题与影响范围 | 触发条件 | 绕行方式 | 负责人和跟进版本 |
| --- | --- | --- | --- |
| {{ISSUE_AND_IMPACT}} | {{TRIGGER}} | {{WORKAROUND}} | {{OWNER_AND_TARGET}} |

- 未覆盖范围 {{UNVERIFIED}}
- 签核决定、签核人和日期 {{DECISION_OWNER_DATE}}
