## Context

- 侧栏样式只有一个载体：`shared/components/AppSidebar.style.css`（543 行，`scoped`，全仓无其它文件写 `.sidebar*` 选择器）。
- 该文件里 11 个文本落点直接引用 T0 刻度：`--app-font` / `--app-font-brand` / `--app-size-*` / `--app-font-weight-*` / `--app-text-*` / `--app-status-*`；同一角色在两三个选择器里重复声明（`.sidebar-menu__item` 与 `.sidebar-menu__label` 各写一遍 20 / 700）。
- 三条隐式继承链：二级导航标签只声明 `font-size`，字重从 `.sidebar-menu__item` 的 700（active 时 800）继承；折叠箭头同样；折叠退出控件不声明字重（靠 `body` 的 700）。
- 6 处排版字面量：徽标 `line-height: 16px`、开发中徽标 `line-height: 15px`、`line-height: 1`（箭头 / 折叠控件 / 退出图标）、四下 `letter-spacing`（`-0.02em` / `0` / `0.06em` / `0.03em`）。
- `body` 已声明 `font-family: var(--app-font)` / `font-size: var(--app-size-sm)`（20）/ `font-weight: 700` / `font-synthesis: weight`；侧栏的字体族与 20px 正文其实来自这条全局链，而不是侧栏自己决定的。
- 既有同族先例：`.sidebar` 已自持 `--sidebar-line`、`--sidebar-border`、`--sidebar-yellow/teal/red`、`--sidebar-group-{data,ai-tasks,ops}`；`tokens.css` 的 `:root` 只放了三个 `--comp-sidebar-*` 颜色。
- 门禁现状：`tests/check-style-gates.mjs` 只校验字号下限、token 引用完整性、几何尺度，不校验「某组件是否走自己的令牌层」；`tests/shared/p0/WorkbenchCrumbs.spec.ts` 已有「读源码 + 正则断言」的先例。

## Goals / Non-Goals

**Goals:**

- 侧栏排版只有一个入口：改 `.sidebar` 的令牌块即可改全侧栏的字体族、字号、字重、颜色、行高、字距。
- 14 个落点全部显式声明字号与字重，不再有隐式继承。
- 除需求方指定的两处调整外零视觉变化：其余落点的字号 / 字重 / 颜色 / 行高 / 字距 / 字族令牌值等于改动前的计算值，且等价关系由用例逐落点校验（解析到 px / 字重数字）。两处调整为：一级导航 20/700 → 18/500（当前项 600）、退出按钮由 Arial 兜底改为与侧栏其余文本同字。
- 契约可机械验证：越界写法（字面量、直取 T0、悬空令牌、改落点映射、字族超出登记集合）直接让 P0 用例失败。

**Non-Goals:**

- 不改其余字号与字重刻度值、字体文件、`@font-face`、字库登记与 `fetch_fonts` 取用策略（仅新增 `--font-size-18` 一档用于侧栏导航）。
- 不改侧栏几何、配色、动效、折叠 / 拖拽 / 退出交互与路由。
- 不为其它组件（页头、卡片、表格）建同类角色层——本变更只覆盖 L1 侧栏。
- 不做明暗主题或第二套侧栏皮肤。

## Decisions

### 1. 令牌声明在 `.sidebar` 作用域，不进 `tokens.css`

侧栏是 L1 且只有一个消费者，令牌提升到 `:root` 没有任何复用收益，却会让「改侧栏」变成「改全局唯一真相源文件」，风险面从 1 个组件扩到全站。既有 `--sidebar-line` / `--sidebar-group-*` 已确立「组件自持」的先例，本变更沿用同一规则。

被否的备选：在 `tokens.css` 扩 `--comp-sidebar-*`。否掉的理由是 `frontend-l0-design-tokens` 把 `--comp-<组件>-<场景>` 定义为**通用组件配色档**，把字族 / 字号 / 行高塞进去会扩大该分类的语义；同时改一次侧栏字体就要动 486 行的全局文件。

### 2. 角色令牌层不是 T0 的同值转写，属组件皮肤

`--sidebar-size-nav: var(--app-size-lg)` 与 L0 里被禁止的 `--ai-alias-danger-text` 形态相似，但边界不同：被禁止的是**模块内为通用刻度再包一层同名别名**（会让同一语义出现两个名字）；这里是**共享组件在自己的根类上声明的排版档**，并且 L0 已为共享组件开放 `--comp-*` 场景令牌（`--comp-sidebar-yellow/teal/red` 即在此列）。差异在于角色令牌表达的是「一级导航就该 20px」这个决定，改动它本身就是一次设计决策，而不是把 `--app-size-lg` 换个名字。

因此不在 `frontend-l0-design-tokens` 里加豁免条款：加豁免等于放宽一条全局规则，而本变更并不需要它——组件自持令牌已有先例，spec 增量写在新建的 `frontend/sidebar-typography` 能力里。

### 3. 落点显式声明，取消三条继承链

隐式继承的代价已经发生过一次：二级导航的字重由父级决定，意味着「改一级导航字重」会静默改掉二级导航，而读代码的人看不出这条耦合。改为每个落点声明 `font-size` + `font-weight` 后，父级只影响几何，不影响排版。Specificity 上 `.sidebar-menu__item--sub .sidebar-menu__label`（0,2,0）低于 `.sidebar-menu__item.active .sidebar-menu__label`（0,3,0），active 仍是 800，渲染结果不变。

### 4. 固定像素行高与字距收进令牌，取值不变

徽标高度由 `line-height` 直接决定（16px / 15px），换成 `--app-line-height-tight`（1.25 → 20px）会改变徽标几何，因此保留像素值但收进 `--sidebar-lh-badge` / `--sidebar-lh-badge-dev`，并在 spec 里登记为例外。字距不是刻度体系的一部分，同样收进 `--sidebar-tracking-*` 后集中可改。

### 5. 门禁用例静态解析源码，不引入 CSS 解析依赖

沿用 `WorkbenchCrumbs.spec.ts` 的 `readFileSync` + 正则手法：先剥掉 `@media` 块，再把规则拆成 `selector → body`，然后做四类断言。令牌的「解析值」由用例读 `tokens.css` 自行解析 `--font-size-*` / `--app-size-*` / `--font-weight-*` / `--app-font-weight-*` 得到，因此断言的是**最终 px 与字重数字**，而不是令牌名——这样「零视觉变化」是可机器验证的。

代价：改侧栏字号要同时改用例里的一行期望值。这正是「定型」的意图——改契约需要一次显式确认，而不是随手调一个数。

### 6. 不拆文件

543 行里样式规则约 430 行，拆成 `AppSidebar.tokens.css` 只会多一个 `@import` / 多一个入口，且令牌与消费点分处两个文件反而更难对照。令牌块放在文件顶部、紧邻既有 `--sidebar-line` 一族，是全文件唯一入口。

### 7. 字族维持鸿蒙，不引第二支笔

需求方先要求侧栏切书写体栈、随即改回鸿蒙，最终口径是「侧栏 UI 文本与页面同用 `--app-font`（鸿蒙黑体）」。因此 `--sidebar-font-ui` 保持 `var(--app-font)`，品牌标题保持 `var(--app-font-brand)`（字酷飞扬，与页头、登录页同一支笔）。侧栏里「品牌名」与「导航文本」是两种语义，品牌位不跟随导航文本。

曾为书写体方案加过 `tokens.css` 的 `--app-font-hand` 别名；回退后它没有消费方，已一并删除——零消费方的令牌按 `frontend-l0-design-tokens` 的「不得保留无引用声明」处理，不留在树里等以后误用。

`--sidebar-font-ui` 这条链路的字族**不写死在用例里**：字号与字重仍逐落点钉住（那是刻度契约），字族改为「必须落在 `--app-font` / `--app-font-brand` 两支登记字族内」的允许集合——换字体是设计决策，改一行即可，但不许引入未登记字族。

退出按钮补 `font-family: var(--sidebar-font-ui)`：Element Plus 的 `.el-button` 没有 `font-family` 声明，原生 `button` 走 UA 的 Arial 兜底，是侧栏里唯一的「外来字」。补这一行后它与侧栏其余文本同字，这也是本变更唯一可感知的视觉差异（修复方向）。

### 8. 一级导航 18px，为此在 T0 增加一档字号原子

需求方指定一级导航 20px / 700 → 18px / 500、当前项 600。18px 不在 16 / 20 / 24 三档里，两条路：写组件级 `font-size: 18px` 字面量，或在 T0 加一档。选后者——`frontend-l0-design-tokens` 明确「UI 文本字号 MUST 取 `--app-size-*`」，侧栏不能开这个口子；加了档之后全站可用，但本变更只让侧栏消费。

命名沿用既有数字后缀先例（`--font-size-42`）：T0 原子 `--font-size-18: 18px` + 兼容别名 `--app-size-18`，因此不需要改 `frontend-l0-design-tokens` 的命名规则，只需在该能力的「字号刻度」需求里登记这一档及其唯一消费点。

字重只降一级导航，不连带其它落点：现有 `--sidebar-weight-item`（700）同时被徽标、折叠箭头、底栏用户名、退出按钮消费，直接改成 500 会把按钮和账号名一起变细。因此新增两个只服务一级导航的字重令牌：`--sidebar-weight-nav`（500）与 `--sidebar-weight-nav-active`（600），`--sidebar-weight-item` 保持 700 不动。

字号也做了同样的收敛：`--sidebar-size-nav` 原先被折叠箭头与底栏用户名复用，改成 18 会顺带缩小这两处；因此拆出 `--sidebar-size-mark`（折叠箭头字符，20）与 `--sidebar-size-user`（底栏账号名，20），`--sidebar-size-nav` 只留一级导航项。

字重 500 的现实：鸿蒙字库只有 400 / 600 / 700 三档真字重，请求 500 时浏览器按 400 渲染（`font-synthesis: weight` 只在需要更粗时合成）。观感上接近常规体，比原先的 700 明显变细——这是需求方看过对比图后选定的效果。

导航降到 500 之后，原先 600 的分组标题反而比它下面的导航项更粗，层级倒置。需求方当日再把分组标题定为 400（`--sidebar-weight-group` → `var(--app-font-weight-regular)`），恢复「分组标题更小更淡、导航项更实」的正常顺序；分组标题靠字距 `0.06em`、大写与三组渐变维持可辨识度，不靠字重。

随后底栏账号区（admin / 在线 / 退出 / 折叠态退出图标）统一到 16 / 400：该区此前是 20/700、16/600、16/700 三套口径，比导航项还重，视觉上抢层级。字重上新增 `--sidebar-weight-footer`（400），字号上把 `--sidebar-size-user` 从 20 改为 16——账号区与导航项、徽标共享同一档 16px，但保留独立令牌，便于以后单独调整而不牵动导航。

## 模块防火墙自检

- 跨 App import：无。本变更只改前端 `shared/components` 下的一个 CSS 文件与其用例。
- 禁止跨 App import service / runner / consumer / state_machine：无后端改动。
- INSERT / UPDATE / DELETE 收敛到 api.py：无数据写入。
- 前端不直连数据库；仪表盘不做写操作：无接口与网络改动。
- 新增跨模块依赖：无。`AppSidebar` 仍只被 `App.vue` 引用，未新增任何 import 边。

## Risks / Trade-offs

- **[令牌块变长]** `.sidebar` 顶部新增 32 行声明 → 按空行分组（字族 / 字号 / 字重 / 颜色 / 行高 / 字距），一屏内可读；后续只增不改。
- **[新增字号档的扩散风险]** `--font-size-18` 是全站可用的原子，理论上任何组件都能引用 → spec 里登记「唯一消费点为侧栏一级导航」；若将来有第二个消费点，必须先在该能力里登记，否则算越界。
- **[500 没有真字重]** 鸿蒙只有 400 / 600 / 700，500 实际按 400 渲染，不同浏览器/系统下可能带极轻微合成差异 → 视觉上就是「常规体偏细」；若要求绝对一致，改用 400 或 600 的登记值。
- **[用例变严]** 未来有人调整侧栏字号或字重会被 P0 拦下，需要同步改用例期望值 → 这是刻意的契约确认；报错信息直接指向落点表与 spec 章节。字族不在钉住范围，换字体只改一行。
- **[退出按钮字体改动]** `.logout-btn` 原先走 UA 兜底（Arial），补 `font-family` 后与侧栏其余文本同字 → 这是修复而非回归；若评审要求严格零差异，删掉该行即可，代价是按钮字体继续与侧栏不一致。
- **[行为可见性]** 显式化后「改一级导航字重不再连带二级导航」→ 属期望行为，且当前没有任何位置依赖该连带关系（已核对：二级导航没有独立字重要求）。
- **[与 L0 解读分歧]** 若评审认为角色令牌属「同值转写」→ 决策 2 已记录论证与边界，改法是删掉令牌层、退回直取 T0，回滚成本低于 30 分钟。
- **[正则门禁的边界]** 解析器只覆盖本文件的写法（无嵌套规则、无 `@supports`）→ 文件真出现嵌套时用例会先失败而不是静默放过，属安全方向。
- **[回滚]** 一级导航：`--sidebar-size-nav` 改回 `var(--app-size-lg)`、`--sidebar-weight-nav` 改回 `--app-font-weight-bold`、当前项改回 `--sidebar-weight-item-active`，并删 `--font-size-18` / `--app-size-18`；结构：删除 `.sidebar` 令牌块并把 14 处声明改回 `--app-*`，用例与文档同步删除。回滚不触碰字体资产与其它页面。
