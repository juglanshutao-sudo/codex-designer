# Codex Designer · 许愿创作原生版

让 Codex 自己找题目、选设计、完成真实功能，并用运行证据交付。适合“给我做点有意思的东西”，也支持明确目标的 UI/UX 设计和截图评审。

本版直接在当前 Codex 环境工作，已移除 Antigravity 协作、Codex Desktop 队列、线程数据库和旧安装器。保留设计发散、视觉纪律、截图盲审、HTML/SVG 检查；新增自主选题、可选工具路由、实际验收和按授权保存仓库的流程。

当前原生版位于 [`feat/codex-wish-native`](https://github.com/juglanshutao-sudo/codex-designer/tree/feat/codex-wish-native) 分支。下方克隆命令会明确取得这个版本。

## 直接使用

**完整自由创作提示词：** [prompts/wish-mode-full.zh-CN.md](prompts/wish-mode-full.zh-CN.md)。可全文复制，它包含选题、工具、设计、实现、测试及保存到 `juglanshutao-sudo/codex-random/<slug>/` 的约定，不依赖此前聊天。

**技能入口：** [SKILL.md](SKILL.md)。已经安装此技能时，可以这样给 Codex 下任务：

```text
使用 $codex-designer。你自己选择一个有意思的项目，先检查 codex-random
已有内容避免重复，再选题、设计、实现、验证。普通设计和技术决策由你做。
完成后按我已授权的范围，保存到 juglanshutao-sudo/codex-random 的独立目录。
详细要求按 prompts/wish-mode-full.zh-CN.md 执行。
```

完整提示词优先于这个简写示例；如果当前环境无法读取提示词文件，请直接粘贴全文。使用别的保存目标时，先修改完整提示词中的仓库与路径。

## 安装

从仓库根目录执行，使用 Python 3.10+；macOS/Linux 如果只有 `python3`，将下方 `python` 替换为 `python3`。辅助工具没有第三方 Python 依赖。

```bash
git clone --branch feat/codex-wish-native --single-branch https://github.com/juglanshutao-sudo/codex-designer.git
cd codex-designer
python scripts/install_codex_skill.py --project /path/to/your/existing-project
```

`--project` 安装到目标项目的 `.agents/skills/codex-designer/`。如果希望多个项目共用，改用：

```bash
python scripts/install_codex_skill.py --user
```

用户级位置为 `~/.agents/skills/codex-designer/`。这是 Codex 支持的技能发现路径，见 [官方 Skills 文档](https://developers.openai.com/codex/skills/)。`--project` 与 `--user` 二选一；选择安装范围不会自动授予项目开发、账户操作或仓库推送权限。

更新已有安装时，在已经更新的本仓库副本中显式加 `--update`：

```bash
python scripts/install_codex_skill.py --project /path/to/your/existing-project --update
```

默认拒绝覆盖已有目录，拒绝替换符号链接。更新先复制新内容，再把原安装备份到 `.agents/skill-backups/`，随后启用新目录；启用失败会尝试恢复旧目录。备份在 skills 扫描目录之外，避免重复发现旧版本。跨平台更新使用两次目录重命名，有短暂切换窗口，不保证进程并发更新安全。

安装后让目标 Codex 会话重新发现技能；若尚未显示，重新打开会话。此仓库的安装器只复制本技能，不批量安装推荐库。

## 创作如何推进

| 阶段 | 自主执行的事 | 完成依据 |
|---|---|---|
| 选题 | 查已有项目，至少 6 候选 / 3 类，自选一个 | 核心机制、新意、范围和最大假设清楚 |
| 试验 | 对最大风险做有边界的最小验证 | 实际结果能支撑继续，或及时缩小/换题 |
| 设计 | 新界面比较 4 个方向，自选一项 | 视觉表达机制，风格统一且可读可操作 |
| 实现 | 在当前环境完成连贯主流程 | 计算、状态和输入反馈真实可用 |
| 验收 | 功能操作 + 实际截图 + 可用时独立盲审 | 有观察证据、修复和复验，不用分数通关 |
| 保存 | 按用户已有授权提交和推送 | 远端提交和关键文件被实际核验 |

明确题目的改动直接从相关阶段开始。四方向不等于制作四个完整产品，六候选也不需要生成六份长报告。最多两轮有目的的视觉优化；关键功能错误仍需修复或标明未完成。

## 可选工具库

完整用途、精确来源、兼容限制和回退见 [wish-toolkit.md](references/wish-toolkit.md)。

| 需要 | 可选来源 |
|---|---|
| 找题目、识别假设 | [phuryn/pm-skills](https://github.com/phuryn/pm-skills) |
| 可复现生成艺术 | [algorithmic-art](https://github.com/anthropics/skills/tree/main/skills/algorithmic-art) |
| 程序化视频 | [Remotion Skills](https://github.com/remotion-dev/skills) |
| 工程主流程 | [Superpowers](https://github.com/obra/superpowers) 或 [GSD Core](https://github.com/open-gsd/gsd-core)，最多一套 |
| 机器人/研究问题 | [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) 的相关方法及 Codex 适配 |
| 运动、自然系统与原理实现 | [The Nature of Code](https://natureofcode.com/) 与 [Build Your Own X](https://github.com/codecrafters-io/build-your-own-x)，两者是参考资料 |
| Web 真实操作与截图 | [OpenAI Skills](https://github.com/openai/skills) 中当前可用的 Playwright 能力，或环境已有浏览器工具 |

推荐不表示已经安装。先判断任务需要，再读取当前版本、检查依赖并使用；缺失时采用能执行的替代，诚实记录限制。没有浏览器或真实截图时，视觉验收保持未完成。

## 辅助 CLI

```bash
python scripts/codex_designer.py doctor
python scripts/codex_designer.py prepare discover "自主选一个有趣的项目" --project /path/to/project -o notes/discovery.md
python scripts/codex_designer.py prepare design "为核心交互选择设计" --project /path/to/project -o notes/design.md -f brief.md
python scripts/codex_designer.py prepare critique "主流程可读可操作" --project /path/to/project -o notes/critique.md -i screenshots/desktop.png
python scripts/codex_designer.py prepare delivery "核实实际完成与保存" --project /path/to/project -o notes/delivery.md
python scripts/codex_designer.py validate html index.html
python scripts/codex_designer.py validate svg icon.svg --fix-amp
```

`doctor` 只报告工具是否可发现，不验证登录状态或项目依赖。`prepare` 仅写一份**待执行的指令材料**，不调用模型、操作浏览器、运行测试或推送。相对 `-f/-i/-o` 路径以 `--project` 为基准；输出必须是项目内的新 `.md`，拒绝覆盖和路径逃逸。`critique` 无图时明确记录缺少证据，不生成评价通过结论。有图仍需评审者实际打开图片。

`validate` 是有限的文件结构检查，不能代替运行验证；只有显式 `svg --fix-amp` 才修改指定 SVG。更多规则见 [CLI 说明](references/prompts.md)。

## 文件导航

- [SKILL.md](SKILL.md)：当前 Codex 读取的核心流程。
- [完整中文提示词](prompts/wish-mode-full.zh-CN.md)：一次自主创作的可复制任务书。
- [可选工具库](references/wish-toolkit.md)：项目/Skill 的用途、边界和回退。
- [设计方法](references/design-methodology.md) 与 [视觉语言](references/craft-patterns.md)：如何选择和检查。
- [视觉范例](examples/README.md)：按需读取单个表达方向。
- [验收与保存格式](references/delivery.md)：如实记录实际结果。
- [codex-random 的 AGENTS 模板](templates/codex-random-AGENTS.md)：按需合并，避免覆盖既有约定。

## 验证与迁移

```bash
python -m unittest discover -s tests -v
python scripts/codex_designer.py doctor
```

测试覆盖原生任务材料、缺失证据、输入/路径边界、HTML/SVG 结构、安装备份和失败恢复。它们验证工具行为，不证明未来生成作品一定有趣或视觉优良。实际核验记录见 [verification.md](docs/verification.md)。

本次是原生工作流改版，旧 `threads`、`baseline`、`dispatch`、`prepare diverge/ui/ux/html/svg` 命令不再提供。使用 `prepare discover/design/critique/delivery`；普通 UI/UX 或 HTML/SVG 创作可以直接对当前 Codex 发出自然语言任务。旧实现可从 Git 历史查看，不作为本版运行路径。

## 来源与许可

本仓库早期设计方法改编自 [oil-oil/grok-designer](https://github.com/oil-oil/grok-designer)。本版保留发散、独立视觉观察和减法收尾思路，重新实现为 Codex 原生工作流，去掉无配套证据的成功率、审计数量和主观分数保证。采用 [MIT License](LICENSE)；外部参考与素材遵守各自许可。
