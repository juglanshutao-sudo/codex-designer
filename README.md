# Codex Designer — Antigravity 指挥 Codex Desktop 的零 API 设计协作工作流

> 改编自 [`oil-oil/grok-designer`](https://github.com/oil-oil/grok-designer)（前身为 Gemini Designer），并完整融入其配套的双钻石（Double Diamond）发散流程、空上下文 10 分制盲审与减法收尾方法论：**彻底移除 ZenMux / Grok API、API Key 与 `credential-ui`**，改为 **Antigravity（设计总监 & 空上下文盲审验收） + 本地 Codex Desktop（代码落地 & 备选方案执行）** 的零额外费用跨模型闭环。

## 为什么这样改？

大模型默认输出“蓝紫渐变 + 圆角卡片 + 左文右图 + emoji + 到处写说明文字”的根源不是模型太弱，而是工作流把模型留在了“可预测平均值区间”。真正提升 UI/UX 品质靠的是流程改造：

1. **双钻石 4 阶段（发散 → 聚焦 → 打磨 → 收敛）**：用 `diverge` 强制拉出 4 个字体/配色/布局/负空间完全不同的方案；挑中张力方向后聚焦细化，并主动用 `image-generator` 生图/透明素材或轻量化着色器抬升“代码感”；最后做减法并把核心文案交还给人定稿。
2. **空上下文 10 分制盲审（`critique`）**：主对话带着历史代码包袱容易“在旧方案上雕花”。验收时先由 Antigravity 内置 `browser` 子代理打开真实页面交互并截图，再新开一个**只看截图、不看代码**的空上下文子代理按顶级设计工作室标准打分（满分 10 分，**≥ 9 分才过关**），抓出 AI 味并给出敢破敢立的可执行改法，派回 Codex Desktop 迭代。
3. **196 站实战提炼的工程与视觉防坑库（`craft-patterns.md` + 派单硬约束）**：吸纳 `motionsites-196-complete` 196 个真实前端构建与 17 道 QA 闸门复盘——内置 6 套工作室级字体/动效原型（如 `Instrument Serif` + `Barlow`、`cubic-bezier(0.22, 1, 0.36, 1)` 缓动、鼠标/滚动逐帧驱动、克制液态玻璃），并在每份 Codex 任务单自动注入防坑硬约束（Tailwind v4 `@layer base` 防间距归零、`z-0 / relative z-10` 防视频盖死前景、禁止未授权环境辉光、对比度与 `onError` 兜底），同时在浏览器验收时落实「先截图 → 再查设计单 → 再核源码」三步互证以消除 49% 误报。
4. **零外部 API 费用**：Antigravity 当前模型与本地 Codex Desktop 天然构成跨模型互补，全流程走你本机登录态，不读也不存任何外部 API Key。
5. **无缝兼容 `codex-orchestrator`**：继续沿用 `.codex-tasks/` 任务单、未提交基线保护、严格文件白名单、禁止 `git commit` 与最多 2 轮自动返工闭环，并动态定位最新 `OpenAI.Codex` Appx 路径下的 `codex.exe`。

## 核心模式一览（8 种设计模式 + `implement` 派单）

| 命令 | 用途 | 适用阶段 |
| :--- | :--- | :--- |
| `diverge` | 一次发散 4 个在字体、配色、布局、负空间上完全不同的方向（支持 `--seed auto` 隐藏灵感种子） | 双钻石·发散 |
| `direction` | 提炼设计意象 Markdown、反 AI 模板规避清单与材质/动效节奏 | 双钻石·聚焦 |
| `html` | 生成完整自包含 HTML 概念稿或多方案对比页（带完整性校验） | 概念验证 / AB 对比 |
| `svg` | 生成 XML 合法的 SVG 图标、插画或纸墨手写字标（带 `--fix-amp` 校验） | 品牌 / 资产 |
| `ui` | 视觉层次、排版、色彩、留白、质感评审（含既有组件复用提醒与 `Do not change` 清单） | 视觉精细评审 |
| `ux` | 任务模型、控件选型、认知负荷、全状态反馈（loading/error/empty/success 等）评审 | 交互结构评审 |
| `ui,ux` | 并行独立输出 UI 与 UX 两份评审，汇总时 UX 结构决策优先 | 综合评审 |
| `critique` | 空上下文 10 分制工作室盲审（只看截图，罚扣 AI 味，≥ 9 分通过，输出减法与破局改法） | 双钻石·收敛验收 |

## 目录结构

```text
codex-designer/
├── SKILL.md                         # Antigravity Skill 入口指令
├── README.md                        # 本说明文档
├── references/
│   ├── craft-patterns.md            # 8 大实测流派原型、7 大真实 CSS/图层防坑与三步审计法
│   ├── design-methodology.md        # 双钻石流程、8 组实战提示词、生图/着色器与减法收尾指南
│   ├── prompts.md                   # 8 种设计模式与反 AI 模板准则速查
│   └── codex-handoff.md             # Codex Desktop 派单、空上下文盲审闭环与浏览器验收协议
├── examples/
│   ├── README.md                    # 5 套脱敏黄金规格提示词范本索引（按需读取）
│   ├── 01-obsidian-architectural-grid.md
│   ├── 02-daylight-editorial-serif.md
│   ├── 03-highkey-alabaster-hud.md
│   ├── 04-kinetic-magazine-stagger.md
│   └── 05-tactile-paper-directory-and-cards.md
├── scripts/
│   ├── codex_designer.py            # 核心 CLI（自检、线程查找、上下文打包、HTML/SVG 校验、Codex 派单）
│   ├── design_prompts.py            # 8 大设计模式系统提示词模板库
│   ├── codex-designer               # Bash 启动脚本
│   ├── codex-designer.cmd           # Windows CMD 启动脚本
│   ├── install_skill.ps1            # 一键安装为 Antigravity 全局 Skill
│   └── install_skill.sh             # POSIX 安装脚本
└── tests/
    └── test_codex_designer.py       # 离线全量单元测试（不依赖任何外部 API）
```

## 安装与自检

```powershell
git clone https://github.com/juglanshutao-sudo/codex-designer.git
Set-Location .\codex-designer
powershell -ExecutionPolicy Bypass -File .\scripts\install_skill.ps1
```

## 常用 CLI 示例

在目标项目根目录打开 PowerShell，设置已安装的脚本路径并运行自检。

```powershell
$designer = Join-Path $env:USERPROFILE '.gemini\config\skills\codex-designer\scripts\codex_designer.py'
python $designer doctor

# 1. 双钻石发散：生成 4 个完全不同风格的方案包（附带自动随机隐藏种子）
python $designer prepare diverge "为我的效率工具设计首页" --seed auto -o hero-diverge.md

# 2. 空上下文 10 分制盲审：仅传实时截图给干净评审子代理
python $designer prepare critique "按顶级工作室标准盲审首页，目标 >= 9 分" -i .\shot.png -o hero-critique.md

# 3. 打包完整 ui,ux 评审上下文
python $designer prepare ui,ux "评审标签编辑器交互与视觉层次" `
  -f .\src\TagEditor.tsx -f .\src\tokens.css -i .\shot.png -o tag-editor-review.md

# 4. 校验生成的 HTML 或 SVG 完整性
python $designer validate html .\designs\landing.html
python $designer validate svg .\icons\wordmark.svg --fix-amp

# 5. 生成 .codex-tasks 任务单并派发到本地 Codex Desktop 线程
python $designer dispatch implement "按评审意见做减法并落实 9 分改版" `
  --project . --allow "src/components/Hero.tsx" --verify "npm run build"
```
