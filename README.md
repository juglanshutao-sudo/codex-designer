# Codex Designer — Antigravity 指挥 Codex Desktop 的零 API 设计协作工作流

> 改编自 [`oil-oil/grok-designer`](https://github.com/oil-oil/grok-designer)：完整保留其 **6 大 UI/UX 设计评审与出稿能力**（`ui`、`ux`、`ui,ux`、`direction`、`html`、`svg`）及反 AI 模板审美规范，**彻底移除 ZenMux / Grok API、API Key 与 `credential-ui`**，改为 **Antigravity（设计总监 & 独立视觉验收官） + 本地 Codex Desktop（代码落地 & 可选备选方案执行者）** 的零额外费用跨模型闭环。

## 为什么这样改？

原版 `grok-designer` 的核心价值是**跨模型审美互补**（写代码的模型不自己批自己的视觉作业），但缺点是需要接入第三方 ZenMux API 计费，且依赖外部 Playwright 或人工看效果。

在 **Antigravity + Codex Desktop** 组合中：
- **天然跨模型**：Antigravity 当前对话模型（如 Gemini / Claude）与本地 Codex Desktop（GPT/Codex）本就是两套不同模型。
- **零外部 API 费用**：直接复用你本机的 Antigravity 与 Codex Desktop 登录态，不读也不存任何外部 API Key。
- **自带真实浏览器视觉验收**：Antigravity 内置 `browser` 子代理可以直接打开网页、操作交互状态并截图看图，不再“盲审”。
- **无缝兼容 `codex-orchestrator`**：继续沿用 `.codex-tasks/` 任务单、未提交基线保护、严格文件白名单、禁止 `git commit` 与最多 2 轮返工闭环，并修复了写死旧版 `OpenAI.Codex` 安装路径的问题（动态查找当前最新版本 `codex.exe`）。

## 角色分工与工作流

```text
用户提出设计/优化需求
   │
   ▼
[Antigravity：设计总监]
   ├─ direction / html / svg：按反 AI 模板规范出设计意象或概念稿（本地脚本做结构校验 + browser 截图确认）
   ├─ ui / ux / ui,ux：结合源码与 browser 实时截图，独立产出 UX 结构建议 + UI 视觉优化 + Do Not Change 清单
   │   （可选：也可通过 dispatch 让 Codex Desktop 同步出一版备选草案做 AB 对比）
   ▼
用户确认方向（若已授权则直接推进）
   │
   ▼
[codex_designer.py dispatch]
   ├─ 校验 state_5.sqlite 中 cwd 精确匹配的 Codex 线程 ID
   ├─ 自动保护 .codex-tasks/000-baseline-*.txt 基线
   └─ 生成任务单 .codex-tasks/<NNN>-<slug>.md 并执行 codex.exe queue --thread <ID> --resume
   │
   ▼
[Codex Desktop：实施执行者]
   └─ 复用项目既有组件与 Token 落地改动、跑本地构建/单测、产出 report-r1.md
   │
   ▼
[Antigravity：跨模型视觉验收]
   ├─ 核查 git diff 与基线、亲自复跑测试
   ├─ 调用内置 browser 子代理实测交互流 + 截图
   └─ 对照设计单执行独立 ui,ux 验收；不达标则 dispatch --round 2 返工（最多 2 轮）
```

## 目录结构

```text
codex-designer/
├── SKILL.md                      # Antigravity Skill 入口指令
├── README.md                     # 本说明文档
├── references/
│   ├── prompts.md                # 6 大模式规范与反 AI 模板准则
│   └── codex-handoff.md          # Codex Desktop 派单、基线保护与浏览器验收协议
├── scripts/
│   ├── codex_designer.py         # 核心 CLI（环境自检、线程查找、上下文打包、HTML/SVG 校验、Codex 派单）
│   ├── design_prompts.py         # 6 大设计模式提示词模板库
│   ├── codex-designer            # Bash 启动脚本
│   ├── codex-designer.cmd        # Windows CMD 启动脚本
│   ├── install_skill.ps1         # 一键安装为 Antigravity 全局 Skill
│   └── install_skill.sh          # POSIX 安装脚本
└── tests/
    └── test_codex_designer.py    # 离线全量单元测试（不依赖任何外部 API）
```

## 安装与自检

1. 在 PowerShell 中克隆仓库并安装到 `~/.gemini/config/skills/codex-designer`。请先安装 Git 和 Python 3.11 或更高版本。

```powershell
git clone https://github.com/juglanshutao-sudo/codex-designer.git
Set-Location .\codex-designer
powershell -ExecutionPolicy Bypass -File .\scripts\install_skill.ps1
```

2. 安装脚本会自动运行环境体检。以后可以在目标项目根目录打开 PowerShell，设置脚本路径并再次自检。

```powershell
$designer = Join-Path $env:USERPROFILE '.gemini\config\skills\codex-designer\scripts\codex_designer.py'
python $designer doctor
```

## 常用 CLI 命令

```powershell
# 1. 查询当前项目对应的 Codex Desktop 线程 ID（严格匹配 cwd）
python $designer threads --cwd .

# 2. 为 Antigravity 打包完整的 ui,ux 评审上下文（含多文件与截图尺寸校验）
python $designer prepare ui,ux "评审标签编辑器交互与视觉层次" `
  -f .\src\TagEditor.tsx -f .\src\tokens.css -i .\shot.png -o tag-editor-review.md

# 3. 校验生成的 HTML 或 SVG 完整性（含可选 --fix-amp 自动转义裸 &）
python $designer validate html .\designs\landing.html
python $designer validate svg .\icons\wordmark.svg --fix-amp

# 4. 生成 .codex-tasks 任务单并派发到本地 Codex Desktop 线程（--dry-run 可先只生成任务单不入队）
python $designer dispatch implement "按确认稿改造 TagEditor 为内联 Chip 编辑器" `
  --project . --allow "src/components/TagEditor.tsx" --verify "npm run build"

# 5. 让 Codex Desktop 独立出一版对比 HTML 草案（跨模型 AB 对比）
python $designer dispatch html "生成第 2 个独立首页概念稿" `
  --project . -f .\brief.md -o option-2.html
```

## 在 Antigravity 对话中怎么用？

安装全局 Skill 后，在任意项目中直接对 Antigravity 说：

- `用 codex-designer 的 ui,ux 模式结合浏览器截图评审当前页面，不要改动代码，先给我修改清单。`
- `用 codex-designer 先出 direction 设计意象和一版 HTML 概念稿，浏览器预览确认后，再派单给 Codex Desktop 落地。`
- `Codex 改完了，请用浏览器打开看看效果并按 codex-designer 做跨模型视觉验收，有问题开返工单给 Codex。`
- `让 Codex Desktop 按 codex-designer 的 html 规范再出一版备选方案对比一下。`

## 许可证与致谢

Codex Designer 使用 [MIT 许可证](./LICENSE)。六种设计模式、部分提示词与校验逻辑改编自 [oil-oil/grok-designer](https://github.com/oil-oil/grok-designer)。
