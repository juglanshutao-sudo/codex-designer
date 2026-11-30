# Wish 可选工具与参考库

**资料核查日期：2026-12-01。** 此日期描述本次资料核查，不表示工具已经安装，也不保证链接、命令、许可或兼容性以后不变。安装或调用前读取当时仓库说明与目标 Skill 原文，确认当前 Codex 环境实际支持的能力。

本清单服务于自由创作的选题、实现与验收。**按项目选少量能力，不安装全套大杂烩。** 未安装、不可访问、缺少模型或运行时、权限不足，都不能被写成“已使用”。可以记录采用了某项公开方法，但必须与实际调用 Skill 区分。

## 目录

- [选择顺序与边界](#选择顺序与边界)
- [产品发现：pm-skills](#产品发现pm-skills)
- [生成艺术：algorithmic-art](#生成艺术algorithmic-art)
- [程序化视频：Remotion](#程序化视频remotion)
- [主编排：Superpowers 或 GSD](#主编排superpowers-或-gsd)
- [研究与机器人选题：ARIS](#研究与机器人选题aris)
- [原理参考：The Nature of Code](#原理参考the-nature-of-code)
- [实现题目参考：Build Your Own X](#实现题目参考build-your-own-x)
- [浏览器验证：OpenAI Skills / Playwright](#浏览器验证openai-skills--playwright)
- [界面创作：Codex Designer 原生版](#界面创作codex-designer-原生版)
- [最小组合与记录方式](#最小组合与记录方式)

## 选择顺序与边界

1. 先确认题目要验证什么，再查已安装工具与仓库。普通项目无需为了“用了很多 Skill”而增加安装或依赖。
2. 确认具体 Skill 是否存在、适用文件、可执行工具、运行时、许可与平台限制。仓库可读不代表安装成功，文件已下载不代表功能可运行。
3. 主编排至多一套。专业 Skill 只提供当前步骤的方法，不应递归启动自己的完整项目流程或形成重复审批。
4. 用户已经授权的设计选择、开发和验证自主执行；缺少能力时优先采用可行替代。外部写入、费用、账号权限与不可逆操作遵守实际授权，禁止借兼容处理绕过限制。
5. 把使用结果写入项目 README：名称、来源、版本或读取日期、用途、实际执行内容、限制与替代。没有执行的内容明确写为参考。

## 产品发现：pm-skills

**官方来源：** [phuryn/pm-skills](https://github.com/phuryn/pm-skills)。仓库内模块：`pm-product-discovery`。

**用途与何时用：** 题目过于宽泛、候选太相似、对用户价值缺少判断，或要区分功能诉求与真正机会时，选择相关方法。自由创作通常只需要一次有范围的发现过程，不需要把整套产品管理文档逐份生成。

| 方法 | 在 Wish 中的具体用途 | 使用边界 |
| --- | --- | --- |
| `brainstorm-ideas-new` | 发散至少 6 个、覆盖至少 3 类的候选 | 不把随机换主题当作新机制 |
| `identify-assumptions-new` | 识别体验价值、技术与资源假设 | 假设是待验证判断，不是用户研究结论 |
| `prioritize-assumptions` | 找出应先做 spike 的最大不确定性 | 不用评分表替代实际验证 |
| `opportunity-solution-tree` | 把目标、机会、方案和实验连起来 | 可用简短文字表达，无需强行画大图 |
| `analyze-feature-requests` | 处理确实存在的功能诉求与证据 | 没有真实请求时跳过，不捏造访谈或样本 |

已核实的目录定位示例：[`pm-product-discovery/skills/brainstorm-ideas-new`](https://github.com/phuryn/pm-skills/tree/main/pm-product-discovery/skills/brainstorm-ideas-new)。其他方法从模块内按名称定位，并以当时目录为准。

**兼容局限：** `/discover` 属于该项目的 Claude 命令接口，不是通用 Codex 命令。Codex 应用自然语言请求可用 Skill，或读取方法后按步骤执行；不要复制一个斜杠命令就宣称已经调用成功。

**回退：** 自行写候选表、关键假设和一个最小验证。明确“采用产品发现方法”，不写“已安装并运行 pm-skills”。

## 生成艺术：algorithmic-art

**官方来源：** [anthropics/skills](https://github.com/anthropics/skills)；[algorithmic-art 目录](https://github.com/anthropics/skills/tree/main/skills/algorithmic-art)。

**用途与何时用：** 核心体验是 p5.js 生成艺术、粒子、流场、种子控制、参数探索或可复现的视觉作品时使用。它能提供创作方法与实现纪律，不只是给普通界面加一层随机背景。

**兼容局限：** 原 Skill 包含固定的 Anthropic 查看器 UI 模板要求。需要独立产品视觉时，先核对原模板和要求，再明确制作 Codex 适配版本；记录保留的种子、参数、重现和导出能力，以及调整的界面。不要声称“原版任意改 UI 也完全兼容”，也不要让模板品牌与控件强行占据不适合的产品。

**回退：** 用项目已有 Canvas、SVG、WebGL 或 p5.js 能力实现算法，给出可重现的 seed、参数和输出。没有绘图库时采用原生实现或收缩效果，不伪造渲染结果。素材、代码和模板复用遵守各自许可证。

## 程序化视频：Remotion

**官方来源：** [remotion-dev/skills](https://github.com/remotion-dev/skills)、[Agent Skills 文档](https://www.remotion.dev/docs/agents/skills)与 [Codex 插件文档](https://www.remotion.dev/docs/agents/codex-plugin)。

**用途与何时用：** 项目需要代码控制时间线、程序化视频、参数化片段、演示片或视频输出时使用。先确定成片在核心体验中的作用，再承担渲染依赖。

**兼容局限：** 需核实该版本 Skill 的 Codex 安装方式、项目依赖、渲染运行时与部署条件。Remotion 的视频制作能力不能替代游戏、实时物理仿真或持续交互的运行时引擎。输出格式、性能与服务费用以实际环境验证为准。

**回退：** 若视频只是可选展示，交付真实可操作的本体与截图，记录没有视频导出。若导出是核心要求，可选择环境已有的编码工具，但必须实际生成并检查文件，不把预览页面称作成片。

## 主编排：Superpowers 或 GSD

**官方来源：** [obra/superpowers](https://github.com/obra/superpowers)；[open-gsd/gsd-core](https://github.com/open-gsd/gsd-core)。

**用途与何时用：** Superpowers 可用于有明确工程边界的规划、实施、调试与验证；GSD 路线可用于需要持续里程碑、上下文与任务管理的较大项目。按当前版本和项目规模判断，不把名字当作能力保证。

**兼容局限：** **至多选择一个作为主编排**，也可以采用 Codex 原生轻量计划。不要同时套用两套完整访谈、计划、子代理、测试和审批流程。专业方法可以按需参考，但不能以“参考”之名再启动另一套主循环。用户已经交代的自主权和授权不应被反复重新询问。

此前推荐中的 **`gsd-build` 应按当前迁移说明定位到 `open-gsd/gsd-core`**。安装时核实[各运行时安装说明](https://github.com/open-gsd/gsd-core/blob/next/docs/how-to/install-on-your-runtime.md)、目标 Codex 支持及迁移条件；不假设旧路径、旧命令、既有项目状态可无缝沿用。任何来源都不能授予环境不存在的权限。

**回退：** 使用一份短计划、一个最大风险 spike、分阶段实现与实际验收。记录“采用原生流程”，无需为完成小项目临时安装大型编排框架。

## 研究与机器人选题：ARIS

**官方来源：** [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep)。优先从原仓库识别功能和适配方式，避免只根据二次介绍判断。

**精确入口：** [`skills/idea-discovery-robot/SKILL.md`](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/idea-discovery-robot/SKILL.md)；[`skills/skills-codex/README.md`](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/skills/skills-codex/README.md)。

**用途与何时用：** 题目涉及机器人、科研问题、可检验的假设、文献驱动的选题或实验设计时按需采用。先确定问题是否能用当前资源得到证据，再决定是否开展研究链路。

**兼容局限：** 原仓库名称含 Claude，并不意味着其中每个工作流可原样在 Codex 运行；先读 `skills/skills-codex` 的具体适配。研究成果依赖实际数据、可执行仿真、算力或硬件。可视化仿真不是实体机器人实验，示例数据不是真实采集数据，计划中的实验也不是已完成实验。

**回退：** 缺少资源时，把边界收缩到标明假设的可复现仿真或方法验证，或者从候选中换题。没有数据和实验结果时保留“未验证”，不写假论文、假对照、假指标、假显著性或假引用。只有关键假设和实现证据足够时才得出相应结论。

## 原理参考：The Nature of Code

**官方来源：** [natureofcode.com](https://natureofcode.com/)。

**用途与何时用：** 为运动、力、粒子、智能体、自然系统和涌现行为寻找原理与实现线索，适合交互艺术和科学可视化等方向。

**兼容局限：** 这是参考资料，**不是 Skill**。示例的运行环境、版本、许可和物理近似需要逐项核实。漂亮的运动不自动意味着科学模型准确，教学示例也不能直接证明工程结论。

**回退：** 用已掌握的基础原理实现范围明确的小模型，记录方程、假设和边界。需要实时查询而网络不可用时，将具体事实标为待核查；不编造书中内容或声称已阅读无法取得的章节。

## 实现题目参考：Build Your Own X

**官方来源：** [codecrafters-io/build-your-own-x](https://github.com/codecrafters-io/build-your-own-x)。

**用途与何时用：** 当候选只有界面、缺少实现深度时，参考从原理构建系统的题目与教程，寻找解析器、引擎、数据结构、协议等可承担的工程挑战。

**兼容局限：** 这是教程索引，**不是 Skill**，各条目来自不同作者，质量、维护状态、运行时与许可证分别判断。索引收录不代表一套内容适合当前 Codex 环境，也不意味着照抄教程就是原创项目。

**回退：** 选取一个原理问题，自行实现必要的小范围能力，并把它放进有明确用途的完整体验。无法取得教程时不捏造教程细节；实际借鉴的内容和来源写进项目文档。

## 浏览器验证：OpenAI Skills / Playwright

**官方来源：** [openai/skills](https://github.com/openai/skills)；本次核查入口为 [`skills/.curated/playwright/SKILL.md`](https://github.com/openai/skills/blob/main/skills/.curated/playwright/SKILL.md)。使用前仍须核实仓库与本地安装清单，读取实际入口，不把目录位置或执行命令固定为永远有效。

**用途与何时用：** Web 项目存在可操作界面时，实际启动页面、走核心用户流程、查看适用屏幕尺寸、截图并复核问题。可执行的浏览器能力已经存在时就使用，不以“写了测试”代替运行。

**兼容局限：** Skill 文本、Playwright 依赖、浏览器二进制、可访问服务和执行权限是不同条件。工具加载成功不代表页面成功启动；DOM 内容存在不代表图层可见。截图应来自本次实际运行，性能结论应有测量条件。

**回退：** 使用环境已提供的浏览器工具；仍不可用时完成可执行的构建、模型与静态检查，明确标记“未完成视觉验收”及受影响流程。不能虚构截图、盲审或交互测试记录。

## 界面创作：Codex Designer 原生版

**来源：** [juglanshutao-sudo/codex-designer 的 feat/codex-wish-native 分支](https://github.com/juglanshutao-sudo/codex-designer/tree/feat/codex-wish-native)。读取该分支的 Codex 原生版 `SKILL.md`，不要把默认分支的旧协作版当作本版。Wish 完整入口见 [可独立复制的中文提示词](../prompts/wish-mode-full.zh-CN.md)。

**用途与何时用：** 在当前 Codex 环境中直接完成四方向发散、自选方向、实现、实际视觉检查、独立截图盲审和减法收尾。UI 服务于真实功能；无界面的项目采用适合自身的输出质量标准，不硬加网页。

**兼容局限：** 先确认当前安装的是原生版本以及相应工具是否实际可用。4 个方向应在结构与视觉语言上不同；无需做 4 个完整产品。新评审者仅看截图和目标才可称盲审。评分用于定位问题，不能把 9/10 作为完成证明；最多两轮有目的的视觉修复，关键功能问题仍需修复或明示未完成。

**回退：** 无 Skill 时按完整提示词执行同样的设计纪律；无独立评审代理时标为自审；无浏览器时标为未完成视觉验收。不要为缺失能力编写一份“全部通过”的报告。

## 最小组合与记录方式

| 项目情形 | 可选的最小组合 | 不必自动引入 |
| --- | --- | --- |
| 机制明确的交互作品 | 原生计划 + Codex Designer + 实际浏览器验证 | PM 全流程、大型编排、视频导出 |
| 候选很多但价值不清楚 | 产品发现的相关方法 + 一个最大风险 spike | 全套产品文档、虚构用户研究 |
| 可复现的生成艺术 | algorithmic-art 的适配方法 + 原生界面与验证 | 视频引擎、研究实验链路 |
| 机器人或科研仿真 | ARIS 的相关发现方法 + 实际模型/数据 + 验证 | 没有资源支撑的实体实验承诺 |
| 较大、分阶段的作品 | Superpowers **或** GSD + 必要的专业能力 | 第二套主编排和重复审批 |
| 视频就是核心产物 | Remotion + 实际渲染和成片检查 | 将它兼作实时游戏引擎 |

项目 README 可用一段简短记录：`实际调用：……；仅参考：……；采用的版本/读取日期：……；不可用能力及替代：……；尚未验证：……。` 只记录实际发生的事。最终质量由核心体验、可复现运行、验证证据和诚实的限制说明决定，不由工具数量决定。
