# 发布签核清单

版本 `{{VERSION}}` · 冻结版本或多仓库清单 `{{REVISION}}` · 负责人 `{{OWNER}}`

- [ ] **门禁**　在冻结版本运行 `python3 tools/preflight.py`、格式检查、静态检查、测试和构建，确认 CI 通过并附上结果。
- [ ] **评审**　按[评审规范](../.trellis/spec/guides/review-governance.md)完成独立盲审和单人分诊。锁定的 P0/P1 已复测关闭，修复差异和回归用例已验收。若手动启用重大版本终审，确认无新增阻断 P0。
- [ ] **许可与声明**　核对许可、第三方清单和实际随包文件。需要声明时加 `--require-notice`。用 `--snapshot <解包目录>` 核对根文档与 `docs/` 是否齐全。
- [ ] **产物**　核对 `{{ARTIFACTS}}` 的版本、平台与文件名。生成 SHA-256 清单，重新读取待分发文件，逐个比对摘要。可用 `sha256sum -c SHA256SUMS` 或 PowerShell 的 `Get-FileHash -Algorithm SHA256`。
- [ ] **真实环境**　在 `{{TARGET_ENVIRONMENTS}}` 安装待分发产物，运行 `{{SMOKE_COMMANDS}}`，核对核心流程以及适用的升级、回滚路径。
- [ ] **披露与签核**　核对[变更记录](../CHANGELOG.md)，填写下方已知问题和未覆盖范围。报告结论，等待用户明确授权发布。

## Known Issues

每项复制一行，无已知问题时写“无”。

| 问题与影响范围 | 触发条件 | 绕行方式 | 负责人和跟进版本 |
| --- | --- | --- | --- |
| {{ISSUE_AND_IMPACT}} | {{TRIGGER}} | {{WORKAROUND}} | {{OWNER_AND_TARGET}} |

- 未覆盖范围 {{UNVERIFIED}}
- 签核决定、签核人和日期 {{DECISION_OWNER_DATE}}
