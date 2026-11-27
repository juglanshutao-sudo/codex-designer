# Design Modes & Prompt Discipline

`codex-designer` combines the specialized design modes from `oil-oil/grok-designer` with the Double Diamond + Fresh-Context Blind Critique workflow for **Antigravity + Codex Desktop** (zero external APIs).

## 1. Available Commands

| Command | Stage / Role | Required Inputs | Output / Format |
| :--- | :--- | :--- | :--- |
| `diverge` | Double Diamond Stage 1 | Product goal + optional brief (`-f`) / `--seed auto` | 4 sharply contrasting visual directions (`-o <name>.md`) |
| `direction` | Focus & art direction | Product brief / reference page / moodboard | Design imagery Markdown (`-o <name>.md`) |
| `html` | Standalone HTML draft / multi-candidate sheet | Optional brief, brand tokens, reference mockup | Complete raw HTML (`<!doctype html>...</html>`), validated via `validate html` |
| `svg` | Clean SVG icon, illustration, or handwritten wordmark | Optional brand doc / reference | XML-valid `<svg>...</svg>`, validated via `validate svg` |
| `ui` | Visual & UI critique | Target UI files + screenshots (`-i`) + design tokens (`-f`) | Markdown review (`-o <name>.md`) |
| `ux` | UX & task-flow critique | Component logic, hooks/routes, validation + sequential screenshots | Markdown review (`-o <name>.md`) |
| `ui,ux` | Parallel independent UI + UX review | Both UI & state/flow files | Two independent outputs (`*-ui.md`, `*-ux.md`), synthesized with UX first |
| `critique` | Fresh-context 10-point blind studio review | Live screenshot(s) (`-i`) + user goal (**no code baggage**) | `X/10` studio score + bold executable fixes (`-o <name>.md`), pass bar `>= 9/10` |

## 2. 审美红黑榜（负面清单 / 正面清单 / 中性项）

### 负面清单（AI 默认偏好 — 必须规避或在 `critique` 重点扣分）

不做风格限制时模型会自动落向以下安全均值，设计发散与盲审验收一律重点拦截：
1. **蓝紫渐变 / 紫色渐变**：早期 AI UI 最典型的默认皮肤。
2. **大圆角容器、圆角矩形面板**：无脑套圆角卡片框住所有模块。
3. **Emoji 当图标**：用系统 emoji 敷衍替代定制图标或图形语言。
4. **左文右图的标准落地页结构**：千篇一律的 Hero 左右分栏模板。
5. **整页只用一套颜色**：看似出了 4 个版式，配色却还是同一套。
6. **满屏说明文字（Prose everywhere）**：每个区块下面都要硬补一句解释。
7. **抽象、晦涩、隐喻式文案**：空洞的 AI 文艺腔口号，不讲人话。
8. **卡通 / 俗气写实的安全牌**：例如面对「工业控制面板」第一反应做成卡通或低质感拟物。
9. **不断叠加的渐变、发光和层层容器**：无意义光效、描边和嵌套盒子堆砌。

### 正面清单（人类设计师偏好 — 用于主动破局的风格武器库）

在 `diverge` / `direction` / `html` / `critique` 中按场景有针对性地选择组合（切忌大杂烩拼盘）：
1. **大胆像素风**：配合游戏化板块与精美定制图形。
2. **等轴测 45° 3D 城市**：建筑/空间节点即产品功能，文案随场景自然切换。
3. **非常规布局 / 反规则排版**：允许元素贴边、打破常规对称网格。
4. **不和谐配色 + 不和谐字体**：故意制造冲突感与记忆点（同时维持可读性）。
5. **不对称负空间**：留白不居中、不平衡，拉出高级版式张力。
6. **衬线 / 无衬线混用**：把字体本身当成核心视觉风格语言。
7. **极简 / 苹果风**：图像中心网格，果断去渐变、去发光、去多余容器。
8. **工业控制面板风**：克制灰底 + 材质质感/刻度线 + 少量点睛色彩。
9. **材质光影风**：着色器（点阵、波纹、流光、日冕）、水晶玻璃、3D 元素聚焦使用。
10. **动态叙事**：一镜到底、随鼠标位置或页面滚动逐帧播放、绿幕抠像透明循环动效。

### 中性项（风格本身不决定好坏，关键看意图与用法）

- **暗黑风**：问题从来不在暗黑本身，而在于 **「暗黑 + 常规平庸布局」**。
- **渐变、3D、玻璃质感**：有意图、克制地服务核心视觉焦点是加分项；无脑全屏套用就是 AI 味。

## 3. Core Engineering & Review Rules

1. **Break predictable defaults in `diverge` / `direction` / `html`**:
   - Ban blue-purple gradients, rounded SaaS card stacks, split left-text/right-card heroes, emoji icons, and walls of explanatory prose unless explicitly requested.
   - Avoid empty adjectives like `"unique"` or `"random"`; force concrete structural differences in typography, color, layout geometry, asymmetric negative space, and spatial metaphor.
2. **No premature code critique in `ui` / `ux` reviews**: Keep design review strictly focused on what users perceive and operate (hierarchy, rhythm, typography, color, state feedback, task model, recoverability), never CSS lint or engineering debt.
3. **Reuse before invention during implementation**: Instruct Codex Desktop to reuse existing components, selectors, tokens, classes, and layout patterns visible in the codebase.
4. **Preserve stability ("Do not change")**: Every `ui` / `ux` review ends with concrete elements/tokens/flows that must stay untouched.
5. **Recognizable subject & restrained craft elevation**:
   - Spend visual boldness (custom generated imagery via `image-generator`, lightweight shaders/dot-grids/ripples, inline SVG, tactile surfaces) on **one key focal point**; keep surrounding lists, forms, and explanations quiet and scannable.
   - Use realistic domain content—never `lorem ipsum`.
6. **Final Subtraction & Human Copy**:
   - Strip unnecessary gradients, glows, wrapper containers, and "prose everywhere" explanations; express via visuals or hover tooltips.
   - Flag final hero headlines/taglines for user hand-editing when AI prose feels hollow.
7. **Paper-and-ink SVG wordmarks (`svg`)**:
   - Default handwritten wordmarks to hand-shaped paths with pen-pressure/ink tactility and subtle writing animation, escaping bare `&` as `&amp;`.

## 4. Synthesizing `ui` + `ux`

When running combined `ui,ux` review:
1. Present **UX** findings first (task model, control choice such as inline chip editor vs split add/delete inputs, state feedback, friction, recoverability).
2. Present **UI** findings second (hierarchy, typography, spacing, contrast, polish).
3. If UX and UI recommendations conflict, **UX structural decisions take precedence**; explicitly mark which UI tweaks only apply if the affected element remains.
