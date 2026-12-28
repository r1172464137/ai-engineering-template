# 修改前检查

- **先找到所有使用者。** 修改共享值、常量或配置键前，搜索定义、引用、字面量和相关测试。跨仓库接口还要核对生产方、消费方和版本约束。
- **读懂现有约定。** 从真实入口追到调用方，确认数据在哪一层校验，哪些行为由接口契约、测试或注释明确保留。
- **核实 AI 的判断。** 对照同一份冻结代码逐行核对变量、键名和触发路径，运行最小复现。证据不全时列为待实测，先不安排修复。

## 高频防踩坑红线（编码前速查）

- **Web 认证与交互**：会话采用 `HttpOnly + SameSite=Strict` Cookie（禁仅存内存导致刷新退登录）；弹层（Modal / Sheet）同时支持点击遮罩空白与 `Esc` 关闭；2FA 必须两步式且全端一致。
- **公网、NAT 与反代**：禁止用入站源 IP 替代密码学身份认证（`MASQUERADE`/分流/CGNAT 下源 IP 天然漂移）；限流仅采信显式配置的 `TRUSTED_PROXIES` 转发头。
- **跨端客户端**：默认单地址自动发现与自然语言诊断；Android 前台/VPN 服务使用显式 `ACTION_DISCONNECT` Intent 主动停止（勿仅依赖 `stopService()` 触发 `onDestroy()`）；Windows 最终以无黑框一键安装程序交付。
- **打包与容器**：二进制发行包仅留运行文件与合规许可；容器优先静态 musl + `alpine`（或 `scratch`）并以只读、非 root 运行。
- **多 Agent 并行防踩踏**：横向解耦模块或同契约多端任务采用 Wave 0 契约先行 + Wave 1 独立 `worktree` 并行（2–4 路），Rust 等重编译栈通过 `sccache` 共享编译缓存并优先跨工具链分路（禁并发共享同一 `CARGO_TARGET_DIR`）；并行执行者禁止私改锁文件、共享 Schema、版本清单与编译产物；详见[并行编排规范](parallel-orchestration.md)。
- **机械护栏、预算与可观测性**：高频校验（断链、敏感词、格式、单测）固化进 CI/Hooks；为容器体积、建链延迟等核心指标设定量化预算，真机缺陷修复必须补一条“修前必挂、修后必过”的回归测试；客户端与服务端提供结构化诊断摘要（如 `diagnose --json`）便于 AI 秒级排障。

完整实战经验见 [awesome-workflow 踩坑手册](https://github.com/r1172464137/awesome-workflow/blob/main/docs/pitfalls-playbook.md)。涉及独立评审时，按[评审治理规范](review-governance.md)统一分级、分诊和验收。工作范围及授权见 [AGENTS.md](../../../AGENTS.md)。
