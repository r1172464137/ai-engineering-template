# {{PROJECT_NAME}} 设计契约

先写清谁要完成什么任务，哪些数据必须同时可见，操作成功或失败后用户能看到什么。只保留项目实际支持的平台。

## 先定方案，再写组件

1. **设计前置（Design-First）。** 选一条真实路径，如“从几百台设备中找出离线设备，查看详情，再回到原筛选结果”。参考 [New API](https://github.com/QuantumNous/new-api) 的导航与表格、[AxonHub](https://github.com/looplj/axonhub) 的权限矩阵、[Tailscale Web](https://tailscale.com/docs/features/access-control/device-management/how-to/filter) 的设备筛选。每个参考只取与任务相关的部分。
2. **跨模型视觉抽卡（Cross-Model Visual Gacha）。** 规划模型写明窗口尺寸、字段、数据密度、主操作和禁用装饰，生图模型按同一组约束给出 4–6 个候选。用相同内容比较可读性和操作路径，由人选定方案。
3. **写回契约。** 将选图与取舍放入 `docs/design/`。在本文件记录采用的布局、明暗主题、字号和间距、组件变体与空白、加载、错误、无权限状态。交付时用真实控件和代表性数据复查。

## Web 控制台

- **画布。** 在 `SidebarProvider` 下并列放置 `Sidebar variant="inset"` 和 [`SidebarInset`](https://ui.shadcn.com/docs/components/radix/sidebar)。外框承载导航，内层画布承载工具栏、筛选和表格。查看详情后返回原行，保留筛选、分页和滚动位置。
- **样式。** 使用 Tailwind CSS v4 和 shadcn/ui。全局样式保留入口、主题变量和基础重置。删除遗留的全局 `button`、`input`、`select` 外观覆盖。只安装 Tailwind 或用空组件包装裸标签仍会让旧样式支配页面。按钮的 `variant`、`size` 和状态样式由组件统一定义。
- **交互。** 选择、确认和页签使用 [Radix UI](https://www.radix-ui.com/primitives) 的 `Select`、`Dialog`、`Tabs`，详情抽屉使用基于 `Dialog` 的 [shadcn/ui `Sheet`](https://ui.shadcn.com/docs/components/radix/sheet)。[Base UI](https://base-ui.com/) 可供对照，同一控件只用一套键盘和焦点逻辑。
- **中文排版。** 正文、标签、标题用 `400/500/600`，在 Windows 微软雅黑（Microsoft YaHei）上实测，避开 `font-weight: 550`、`650` 带来的假粗体和过黑观感。用字号、灰阶、留白和细边框区分层级，浮层按需用 `shadow-xs` 或 `shadow-sm`。
- **登录与初始化。** 限宽居中，组织名和标识优先于“登录”标题。图形验证码由本服务生成和校验，断开外网仍可刷新。提交账号密码后，仅在服务端要求 2FA 时进入第二步输入动态码。允许粘贴和密码管理器填充。
- **去掉视觉噪声。** 用 [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable) 检视层级和文案。每个区域突出一项主操作。删掉无意义的光晕、渐变、卡片嵌套、彩色标签和重复副标题。图表显示真实数据、时段与单位，数字列用等宽数字。

## 原生桌面

遵循长桥 Longbridge [`nsh-design-guides`](https://github.com/longbridge/nsh/tree/main/skills/nsh-design-guides)。保留系统标题栏、菜单、快捷键与可调整的分栏。使用 NSH 时，在项目控件层封装 `nsh/base` 的语义控件，让页面组合现有控件。不要移植 Web 的 `SidebarInset` 外框、表单密度或浏览器交互习惯。

## 交付检查

[`ui-ux-pro-max`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) 仅作验收清单。按产品任务和平台规范决定视觉方向。

- [ ] 在开发者工具中核对主次按钮、输入框和选择器的计算样式，确保组件变体在悬停、聚焦、禁用和出错时生效。
- [ ] 仅用键盘完成主流程。弹层打开后焦点进入，按 Esc 关闭后焦点回到触发控件。图标按钮有可读名称，状态不只靠颜色区分。
- [ ] 浅色和深色模式下正文对比度均达到 4.5:1。用长译文、窄窗口和系统放大字号检查遮挡、截断和换行。
- [ ] 有登录流程时，断开外网验证图形验证码，分别用开启和关闭 2FA 的账号完成登录。桌面客户端在所支持的系统上复查窗口和快捷键。
