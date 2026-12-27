# 项目路线图（Roadmap）

> 维护者提出问题、缺陷或新需求时无需指定版本号，由 AI 按“单版本主题聚焦、小步快跑”自动归类排入对应里程碑，并同步更新本文件。

## 版本成熟度轨道

本项目遵循四阶段发布轨道：`alpha → beta → rc → stable`。

| 阶段 | 标签格式 | 准入与定位 |
| --- | --- | --- |
| **Alpha** | `vX.Y.Z-alpha.N` | 早期架构验证、内部联调与真机排雷，允许较大交互与配置调整 |
| **Beta** | `vX.Y.Z-beta.N` | 核心链路稳定、主要平台安装包齐备，面向公开试用 |
| **RC** | `vX.Y.Z-rc.N` | 功能冻结，仅修复阻断级问题与回归 |
| **Stable** | `vX.Y.Z` | 正式稳定版本，标签与发行产物不可变 |

## 验收节奏（L1 / L2 / L3 分级）

- **L1（每个功能提交）**：`tools/preflight.py`、格式、Lint、单测、锁文件与构建自动把关。
- **L2（每个功能提交）**：仿真集成、认证/会话回归、最小权限容器冒烟自动把关。
- **L3（每版本合流后仅 1 次）**：由维护者按 [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) 一次性完成真机与生产态体验验收。

---

## 当前规划版本：`v0.1.0-alpha.1`（{{MILESTONE_THEME}}）

- [ ] {{CORE_FEATURE_OR_FIX_1}}
- [ ] {{CORE_FEATURE_OR_FIX_2}}

## 下一规划版本：`v0.1.0-alpha.2`（{{NEXT_THEME}}）

- [ ] {{NEXT_FEATURE_1}}
- [ ] {{NEXT_FEATURE_2}}

## 后续待办池（Backlog）

- {{BACKLOG_ITEM_1}}
