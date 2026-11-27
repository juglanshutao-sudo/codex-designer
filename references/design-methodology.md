# Double Diamond & Fresh-Context Critique Methodology

This playbook distills the design workflow behind `oil-oil/grok-designer` (originally built as Gemini Designer) into concrete steps for **Antigravity + Codex Desktop**.

## 1. Why AI UI Defaults to Mediocrity (and Aesthetic Checklists)

Language models predict probable next tokens under human-preference alignment, so unguided design prompts regress toward the safe mean. Improving AI design quality is therefore a **workflow design problem**, not just switching models.

### 负面清单（Negative Checklist — AI 默认偏好）
- **蓝紫渐变 / 紫色渐变**：默认皮肤陷阱
- **大圆角容器、圆角矩形面板**：到处套框
- **Emoji 当图标**：缺少视觉诚意
- **左文右图的标准落地页结构**：千篇一律的 Hero 模板
- **整页只用一套颜色**：换 4 个版式配色却不变
- **满屏说明文字**：每个区块都补一句多余解释
- **抽象、晦涩、隐喻式文案**：空洞 AI 腔
- **卡通 / 写实的安全牌**：如工业面板被做成俗气卡通/拟物
- **不断叠加的渐变、发光和层层容器**：多余光效与套娃边框

### 正面清单（Positive Checklist — 人类设计师破局方向）
- **大胆像素风**：配合游戏化板块与精美图形
- **等轴测 45° 3D 城市**：建筑即功能，文字随场景变化
- **非常规布局 / 反规则排版**：元素贴边、打破常规网格
- **不和谐配色 + 不和谐字体**：故意制造可控冲突
- **不对称负空间**：留白不居中、不平衡
- **衬线 / 无衬线混用**：把字体本身当成风格语言
- **极简 / 苹果风**：图像中心网格，去渐变、去发光、去多余容器
- **工业控制面板风**：克制灰底 + 材质质感 + 少量色彩
- **材质光影风**：着色器（点阵、波纹、流光、日冕）、水晶玻璃、3D 元素
- **动态叙事**：一镜到底、随鼠标或滚动逐帧播放、绿幕抠像循环动画

### 中性项（Neutral — 看意图与搭配）
- **暗黑风**：问题不在暗黑本身，而在 **「暗黑 + 常规布局」**。
- **渐变、3D、玻璃质感**：有意图地用在焦点处是加分项；无脑套用就是 AI 味。

## 2. The Four-Stage Double Diamond Workflow

### Stage 1 — Diverge (`diverge`)
Before polishing anything, explore **4 genuinely different directions** where **typography, color palette, layout geometry, negative space, and metaphor** all diverge sharply.

- **Avoid empty adjectives** like `"unique"` or `"random"`—they still produce the same purple-gradient SaaS template.
- **Effective divergence levers**:
  1. **Concrete aesthetic/spatial directives**: e.g. `"bold pixel art with game-like sections"`, `"45-degree isometric 3D space where structures represent features"`, `"unconventional layout with asymmetric negative space and bold element edge placement—break standard grid rules while staying cohesive"`.
  2. **Explicit 4-way contrast rule**: require 4 complete variants whose fonts, palettes, layouts, and spatial metaphors have zero overlap.
  3. **Optional hidden seed** (`codex_designer.py prepare diverge ... --seed auto`): uses a random alphanumeric string purely for hidden creative rhythm (never shown in the UI).
  4. **Macro design-imagery brainstorm** (`direction`): ask for many short, broad visual-language hooks first before expanding any detail.

### Stage 2 — Focus (`direction` -> `html` / spec)
Have the user choose the **1 direction with the strongest tension**.

- Refine the **visual intent** conversationally in 1–2 quick strokes (e.g., for an industrial control panel: tactile clickable switches, fine tick marks, continuous hairlines; explicitly reject `"cartoonish"` or `"tacky realism"`, and elevate flat gray gradients with subtle surface grain and one disciplined accent color).
- Once the intent is sharp, go straight to `html` concept draft or implementation spec—do not waste a turn writing an intermediate "meta-prompt".

### Stage 3 — Polish (UX + Visual Craft Elevation)
Turn the chosen concept into a real, usable interface:

- **Complete UX & state feedback** (`ux`): ensure natural task model, right control pattern, and full `loading / error / empty / success / disabled / hover / focus / active` states.
- **Elevate "code feel" into "design feel"**: coding agents default to pure DOM + CSS boxes unless explicitly told otherwise. Actively inject craft where it serves focal hierarchy:
  - Call Antigravity's `image-generator` subagent for bespoke hero artwork, transparent overlays, or surface textures instead of empty CSS boxes or emojis.
  - Use lightweight shaders or CSS/SVG craft (dot matrices, subtle ripples, cursor-tracking ambient glow, hairlines, registration ticks) on **one focal point**, keeping supporting lists/forms quiet.
  - For complex bespoke motion loops, consider frame-scrubbed video/sprite assets synced to scroll or pointer position.

### Stage 4 — Converge (Fresh-Context Blind Critique + Subtraction + Human Copy)

1. **Empty-Context Blind Critique (`critique`, 10-Point Gate)**
   - Why a fresh subagent? After multiple turns, the main conversation accumulates code and layout baggage and starts "polishing inside the old box".
   - Launch a **fresh subagent (`invoke_subagent`) with ONLY the live `browser` screenshot(s) and user goal**—do **not** pass source code or prior turn justifications—using the `critique` prompt (`prepare critique ... -i shot.png -o critique-r1.md`).
   - Required grading rubric:
     - Compare against a **top-tier design studio** and name the #1 gap.
     - Explicitly **penalize AI clichés** (prose-everywhere, purple gradients, nested rounded containers, gratuitous glow, emoji icons).
     - Assign an honest **`X/10` score**. **Target >= 9/10**.
     - Output bold, concrete, executable changes (never vague advice) for **Codex Desktop** to implement (`dispatch implement ...`).
     - Re-capture live screenshot with `browser` and re-run a fresh `critique` subagent until **>= 9/10** (cap automatic rework at 2–3 rounds per user checkpoint so it never loops endlessly).

2. **Final Subtraction Pass (Kill "Prose Everywhere")**
   - Modern models leak "AI taste" most blatantly by explaining everything in extra subtitles, helper paragraphs, and decorative badges.
   - Run an explicit subtraction pass before calling the UI done:
     - Delete descriptive blurbs, marketing filler, unnecessary gradients, outer glows, and nested wrapper cards.
     - Express meaning visually first; keep text labels only for non-obvious icons or move explanations into hover tooltips.
     - Use concrete subtraction commands (e.g. `"simplify layout to an image-centered grid; strip gradients, glows, and unnecessary box containers"`—concrete deletions outperform broad adjectives like `"Apple-like"`).

3. **Human Copy Gate**
   - AI-authored headlines and taglines often sound hollow, abstract, or metaphor-heavy.
   - Surface final user-facing headings, primary CTA labels, and empty-state copy directly to the user for final wording approval or hand-editing—this single human step often produces the biggest perceived jump in authenticity.
