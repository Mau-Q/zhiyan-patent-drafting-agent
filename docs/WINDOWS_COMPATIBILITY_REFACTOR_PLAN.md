# 原生 Windows 兼容重构方案

## 文档状态

- 状态：`IMPLEMENTED_AND_VALIDATED_ON_WINDOWS_PYTHON_3_13`
- 目标平台：Windows 10/11 原生 PowerShell；不以 WSL 作为正式支持前提
- 当前产品边界：本地 CLI 与文件状态 Agent 工作流
- 当前证据：Windows 11、原生 CPython 3.13.3、Node.js 24.18.0、npm 11.16.0
- 未完成矩阵：Windows Python 3.12/3.14、不同中文字体与 Office/WPS 组合

W1–W3 已实施，W4 已完成 Windows Python 3.13 单版本验收，相关代码和证据已纳入 V1.0.2 commit、tag 与公开 Release。W5 的完整三版本支持矩阵以及面向完整 Windows Python 合同的新交付冻结仍未完成。因此当前可以声明“Windows 11 + CPython 3.13 已验证”，不能把 Windows 上整个 `>=3.12,<3.15` 范围一并声明为正式支持。

## 实施结果

- 新增 `scripts/bootstrap.py`、`bootstrap.ps1`、`run_demo.py`、`run_demo.ps1`；原 `.sh` 入口改为跨平台 Python 编排的薄包装。
- Bootstrap 支持 `.venv/Scripts`、`.venv/bin` 与 MSYS 布局探测；Windows 会拒绝 MSYS/MinGW Python 冒充原生 CPython。
- Node 探测优先使用 `npm.cmd`；显式运行锁定 Puppeteer 的安装入口，兼容 npm 阻止未授权 postinstall 的安全策略。
- Doctor 同时检查 npm、`mmdc.cmd`、项目本地 Puppeteer Chrome、Playwright Chromium，并通过 Windows 字体注册表检查配置字体。
- Python 子进程统一使用 UTF-8 编码边界；PowerShell 入口显式设置 `PYTHONIOENCODING=utf-8` 和 `PYTHONUTF8=1`。
- 普通 Windows 用户没有符号链接权限时，测试保留其它路径逃逸断言并只跳过无法建立的 symlink 分支。
- Windows PowerShell 安装入口完整重放通过；W4 初始验收 100 项测试通过，V1.0.2 最终回归扩展到 106/106 通过；Repository verifier 通过；干净源码包 Delivery verifier 通过。
- 最终 Fake Run `20260719105432-841ec752` 以状态码 `10` 中断后跨进程 Resume，生成 6 项 Claims、0 个 Claim Validation Issue、Markdown、DOCX 和 SHA-256，状态为 `demo_completed_with_fixture`。
- Mermaid/Puppeteer 实际渲染 smoke 生成中文 PNG，不只检查可执行文件存在。
- W4 初始兼容阶段未调用真实 Qwen 或真实 CNIPA，Fixture 仍明确标记为非真实外部证据；后续 V1.0.2 真实验收的脱敏结论单独记录在 `REAL_EXTERNAL_VALIDATION.md`。

## 一、当前兼容性缺口

### 1. 安装与 Demo 脚本

现有 `scripts/bootstrap.sh` 和 `scripts/run_demo.sh` 依赖：

- `/bin/sh`；
- `.venv/bin/python`；
- `source`、`mktemp`、`trap`、`rm`；
- POSIX 环境变量赋值；
- POSIX 临时目录和退出码处理。

这些脚本不能在原生 PowerShell 或 CMD 中直接运行。Git Bash 仍会遇到 Windows 虚拟环境使用 `.venv/Scripts/python.exe` 的路径差异；WSL 属于 Linux 运行环境，不等同于原生 Windows 支持。

### 2. 文档命令

README、QUICK_START 和 Delivery Guide 当前以 Bash 命令为主，缺少：

- PowerShell 虚拟环境激活；
- `Copy-Item`、`Remove-Item`；
- `$env:PUPPETEER_CACHE_DIR`；
- Windows 路径与转义示例；
- PowerShell 返回码和 UTF-8 终端说明。

### 3. Doctor 与字体

当前字体检查优先使用 `fc-list`。Windows 通常没有 Fontconfig，因此即使系统已安装可用中文字体，也可能被报告为 `not_available`。

### 4. Node、Mermaid 与浏览器

Vendored Mermaid 工具已包含部分 `mmdc.cmd` 和 Windows 分支，但仍需验证：

- `npm ci` 生成的 `.cmd`/`.ps1` shim；
- 包含空格或中文的安装路径；
- Puppeteer 项目本地缓存；
- Playwright Chromium 安装与启动；
- PowerShell 执行策略不影响本地命令。

### 5. 外部能力与文档导出

Qwen HTTP Adapter 主要使用跨平台 Python 标准库，但以下路径尚无 Windows 实机证据：

- CNIPA Playwright 页面访问、WAF/验证和 UTF-8 输出；
- TXT、Markdown、DOCX、PPTX、PDF 读取；
- Markdown/DOCX 导出；
- 中文字体写入与 Office/WPS 显示；
- 中文路径和长路径。

## 二、重构原则

1. 以跨平台 Python 编排为唯一业务实现，Shell 和 PowerShell 只作为薄入口；
2. 所有子进程使用参数数组，不拼接平台相关命令字符串；
3. 通过 `sys.executable`、`pathlib`、`tempfile` 和显式环境字典处理路径与进程；
4. 不修改 vendored Skill 的业务逻辑，优先在项目包装层适配；
5. 不降低 Fake/Fixture 与真实外部能力的证据边界；
6. 未经实机验证的平台和 Python 版本不得写入正式支持声明；
7. 不引入前端、Web API、数据库、部署平台或多用户系统。

## 三、目标结构

```text
scripts/
  bootstrap.py          # 跨平台安装编排
  bootstrap.sh          # macOS/Linux 薄入口
  bootstrap.ps1         # Windows PowerShell 薄入口
  run_demo.py           # 跨平台 Fake 中断/Resume Demo
  run_demo.sh           # macOS/Linux 薄入口
  run_demo.ps1          # Windows PowerShell 薄入口
  build_delivery.py     # 跨平台、基于 Git commit 的交付归档
```

`bootstrap.py` 负责：

- 校验 Python `>=3.12,<3.15`；
- 创建 `.venv`；
- 根据平台选择 `bin/python` 或 `Scripts/python.exe`；
- 安装带 Hash 的 Python 锁定依赖；
- 使用项目本地 Puppeteer 缓存执行 `npm ci`；
- 安装 Playwright Chromium；
- 失败时返回非零状态且不创建或覆盖 `.env`。

`run_demo.py` 负责：

- 执行 `doctor --fake`；
- 启动 Fake Run；
- 校验状态码 `10`；
- 从 JSON 输出读取 Run ID；
- 在新进程 Resume；
- 校验 `demo_completed_with_fixture`；
- 不依赖 Shell 临时文件或文本管道。

## 四、实施阶段

### 阶段 W1：跨平台脚本核心

- 新增 `bootstrap.py` 和 `run_demo.py`；
- 将现有 `.sh` 改为薄包装；
- 新增对应 `.ps1`；
- 为虚拟环境解释器定位、环境变量传递、退出码和 JSON 解析增加单元测试。

验收：macOS 现有流程保持通过；脚本逻辑测试不依赖真实外部能力。

### 阶段 W2：Doctor 与导出适配

- 统一探测 `mmdc`、`mmdc.cmd` 和 Node/npm；
- 使用跨平台字体枚举方式，Windows 可识别已安装中文字体；
- 检查 Puppeteer 与 Playwright 浏览器可执行文件；
- 对包含空格、中文和长路径的临时目录增加回归。

验收：Doctor 不因缺少 `fc-list` 错报 Windows 字体；DOCX 可选/必需失败语义保持不变。

### 阶段 W3：Windows 文档与配置

- README、QUICK_START 和 Delivery Guide 提供 Bash/PowerShell 分栏命令；
- 增加 PowerShell UTF-8、执行策略、环境变量、清理和常见错误说明；
- 保持 `.env`、Run、输出和真实材料不进入 Git。

验收：新用户只阅读中文文档即可在干净 Windows 环境完成 Fake Demo。

### 阶段 W4：Windows 实机验收

在 Windows 11 干净环境分别验证 Python 3.12、3.13、3.14；如果某版本依赖无可用 Wheel，应缩小支持范围，不允许跳过或模糊记录。

每个受支持版本至少完成：

1. 锁定依赖安装；
2. `npm ci`；
3. Playwright Chromium 安装；
4. compileall；
5. 全量单元测试；
6. repository verifier 与 Delivery verifier；
7. `doctor --fake`；
8. Fake Run 状态码 `10`；
9. 跨进程 Resume；
10. JSON、Markdown、DOCX 与 SHA-256；
11. 中文路径和包含空格路径；
12. ZIP 解压后的同等验证。

真实 Qwen 和真实 CNIPA smoke 分别记录，不得用 Fixture 代替真实成功。

### 阶段 W5：支持声明与冻结

- 汇总 Windows 实机证据；
- 只把实际通过的平台和 Python 版本写入支持矩阵；
- 生成新的版本、交付 ZIP、SHA-256 和解压复验记录；
- 创建独立本地 commit 和 tag；
- 未经明确请求不 push。

## 五、测试矩阵

| 平台 | Python | 离线测试 | Fake Demo | DOCX | Qwen smoke | CNIPA smoke |
|---|---:|---|---|---|---|---|
| Windows 11 | 3.12 | 待验证 | 待验证 | 待验证 | 待验证 | 待验证 |
| Windows 11 | 3.13 | 106/106 通过 | 通过 | 生成成功 | Smoke 与完整 Run 均通过 | Smoke 通过；完整 Run 部分成功并保留限制 |
| Windows 11 | 3.14 | 待验证 | 待验证 | 待验证 | 待验证 | 待验证 |
| Apple Silicon macOS | 已支持范围 | 回归 | 回归 | 回归 | 不强制重跑 | 不强制重跑 |

## 六、风险与回退

- PowerShell 执行策略：`.ps1` 只做薄入口，核心逻辑保留在 Python；
- npm/Chromium 下载失败：保持明确错误，不复用不完整缓存冒充成功；
- 字体差异：字体不可用不冒充视觉 QA 通过；
- CNIPA 外部不稳定：继续保留零结果、部分失败和完全失败语义；
- 长路径：测试目录必须覆盖空格、中文和深层路径；
- 回退：每个阶段一个独立 commit，失败时保留现有 macOS 入口和产品行为。

## 七、完成定义

只有同时满足以下条件，才能把 Windows 写入正式支持范围：

- 原生 PowerShell 无需 WSL、Git Bash、Codex 或编辑器 Agent；
- 干净环境可以独立安装；
- Fake 中断/Resume、DOCX、Artifact Hash 全部通过；
- Windows 全量测试和 Delivery verifier 通过；
- 真实能力未被 Fixture 冒充；
- 中文安装、运行、排错与清理文档完整；
- 交付 ZIP 在 Windows 解压后复验通过。
