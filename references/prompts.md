# 原生任务材料 CLI

主入口为 `scripts/codex_designer.py`，实现位于 `codex_wish.py`。使用 Python 3.10+，不需要额外 Python 包。以下命令应由当前 Codex 会话读取结果并继续执行任务，不会启动另一个模型。

## 能力与边界

| 命令 | 作用 | 不代表 |
|---|---|---|
| `doctor` | 报告 Python、git、node 等环境信息 | 所有可选工具必须安装 |
| `prepare discover` | 生成自主选题和最小试验材料 | 已研究、已选择或已完成项目 |
| `prepare design` | 生成四方向比较、自主选择及实现要求 | 已渲染界面 |
| `prepare critique` | 生成截图盲审材料；无图标缺失证据 | 已打开图片或已通过视觉验收 |
| `prepare delivery` | 生成实际验证和授权保存清单 | 已测试、提交或推送 |
| `validate html/svg` | 检查 HTML/SVG 文件的有限结构规则 | 浏览器运行、无障碍、功能或安全验证 |

不再提供线程查找、桌面数据库、派单、队列或代理间转发功能。外部工具由当前 Codex 环境按需调用。

## 使用示例

```bash
python scripts/codex_designer.py doctor
python scripts/codex_designer.py prepare discover "自主选择有趣的项目并实现" --project /path/to/project -o notes/discovery.md
python scripts/codex_designer.py prepare design "设计可重放的粒子工作坊" --project /path/to/project -o notes/design.md -f brief.md
python scripts/codex_designer.py prepare critique "第一屏能理解并运行粒子规则" --project /path/to/project -o notes/critique.md -i screenshots/desktop.png -i screenshots/mobile.png
python scripts/codex_designer.py prepare delivery "核验主流程和已授权的仓库保存" --project /path/to/project -o notes/delivery.md -f notes/verification.md
python scripts/codex_designer.py validate html index.html
python scripts/codex_designer.py validate svg icon.svg --fix-amp
```

`--project` 为已有项目目录。`-o` 必填，输出限制在该目录内，已有文件不覆盖；需要新材料时换一个明确文件名。`-f` / `-i` 可以重复，输入文件包含敏感信息前应由执行者自行检查。相对输入与输出路径以 `--project` 为基准，绝对输入路径允许指向项目外显式选择的参考。通过 `--help` 查看实际支持的参数和输入上限。

`critique` 不嵌入 `-f` 文件正文，避免源码或实现辩护影响盲审。输出包含图片路径及基础元数据，调用方仍须将图像交给能查看图片的评审者。格式检查无法证明图片来自实际运行；执行者负责实际截图和来源记录。

没有 `-i` 时仍生成可追踪的材料，但标记 `BLOCKED` / 缺少视觉证据。应继续能完成的功能检查并收集截图，不得把成功写出 Markdown 解释成验收通过。

`validate svg --fix-amp` 会就地将裸 `&` 转义，并再次做 XML 结构检查；不用该选项时只读。HTML 检查用于完整静态稿，会拒绝 Markdown 包裹、`file://` 和占位文案；不能用它要求所有框架源码必须是完整 HTML。

## 新评审者的最小输入

传入用户目标、真实截图和需要检查的视口/状态；不要发送源码、作者辩护、历史评分或先前赞美。要求输出：

1. 哪个区域出现了什么可见问题，依据是什么。
2. 对理解、操作或视觉层级造成什么影响。
3. 最小、可执行的修正建议。
4. 不能仅从截图判断的事项。

没有独立评审者时如实标为自审；同一模型的新上下文是独立视角，不是跨模型验证。数值评分不是验收门槛。
