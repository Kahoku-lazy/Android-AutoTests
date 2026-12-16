# 外观令牌：六段命名

> 颜色六段，字体五段。字体不单写字重：字重和粗细是同一件事，只留粗细的数字。最后一段在本文件里永远是 `ui`。
>
> 落点文件是 `frontend/src/shared/styles/tokens/appearance.css`。本文件产出的名字全部以 `-ui` 结尾。
>
> 本文只定名字。现有 `tokens.css` 里的旧名字先不动。

## 公式

颜色：`颜色-色相-明度-彩度-功能-ui`

字体：`字体类型-粗细-大小-功能-ui`

写进 CSS 变量时，两条都带类别前缀：颜色是 `--color-`，字体是 `--font-`。这个前缀只说明「这是颜色」或「这是字体」，避免和以后别的令牌撞名。`font` 不是字重，也不占粗细那一段。

## 1. 段与段不能互相顶替

| 段 | 颜色写什么 | 字体写什么 | 不能写成 |
|---|---|---|---|
| 类别前缀 | `color` | `font` | 不要省略。没有它，`sans` 和 `yellow` 会跟别的系统撞名 |
| 1 | 色相，封闭词表 | 字体类型，封闭词表 | 不写品牌色、皮肤、火焰。那些是功能，不是这一段 |
| 2 | 明度，两位，越大越浅 | 粗细，三位数 | 不用 100–900。不写 regular、bold |
| 3 | 彩度，`s` 加两位 | 大小，像素数 | 彩度不加 `s` 会和明度分不清。大小不写 xs、sm |
| 4 功能 | 一个词。功能或材质，二选一 | 同左 | 不写场景。场景是最后一段 |
| 5 场景 | 本文件固定 `ui` | 同左 | 不写 hover、glow。以后别的文件用 `paint`、`fx`，不改前面 |

颜色在「色相」之前还有类别名 `color`，所以颜色变量是类别前缀再接六段。字体类型本身就是第一段，去掉字重之后变量是 `--font-` 再接五段。

功能这一段原来的写法是「功能/材质/场景」。场景已经固定在最后一段，所以功能段不再写场景，避免同一个词出现两次、各指一件事。

## 2. 颜色

明度是感知明度 L，彩度是 HSL 饱和度。两位数字都来自色值本身，不手编。彩度沿用仓库里已有的写法：`--color-blue-68-s64` 的色值 `#7a8fe2`，测出来就是 L68、S64。

形式：`--color-色相-明度-s彩度-功能-ui`

| 色相，只许这些 | 功能，只许这些 |
|---|---|
| `white` `ink` `red` `orange` `yellow` `lime` `green` `teal` `cyan` `blue` `indigo` `violet` `purple` | `bg` `text` `line` `fill` `shade` `highlight` `core` `main` `glow` `particle` `iris` `reflection` |

这些词不要进颜色名。Brand、Primary、Neutral、Semantic、Skin、Fire、Thunder 是功能或别的系统里的种类，不是色相。Hover、Default 也不进功能段：常态不写 default；悬停是另一条不同明度的颜色，状态写在引用它的控件令牌上。

| 现在的名字 | 按公式写成 | 色值 | 实测 |
|---|---|---|---|
| `--color-yellow-63` | `--color-yellow-63-s92-bg-ui` | `#f7c948` | L63 S92 |
| `--color-yellow-70` | `--color-yellow-70-s96-bg-ui` | `#fcdc6b` | L70 S96。比 63 更浅，所以悬停不是「数字更大就更深」 |
| `--color-blue-82` | `--color-blue-82-s98-bg-ui` | `#a2d1fe` | L82 S98。主按钮底 |
| `--color-blue-68` | `--color-blue-68-s94-bg-ui` | `#60a5fa` | L68 S94 |
| `--color-blue-68-s64` | `--color-blue-68-s64-bg-ui` | `#7a8fe2` | 同明度、彩度不同。没有彩度这一段，这两条会撞名 |
| `--color-red-46` | `--color-red-46-s52-text-ui` | `#b23838` | L46 S52。错误文字 |
| `--color-lime-94` | `--color-lime-92-s41-bg-ui` | `#f3efe2` | 旧名写 94，实测 L92 S41。新名字以实测为准 |
| `--color-orange-76` | `--color-orange-81-s20-fill-ui` | `#d8d2c4` | 旧名 76 对不上明度也不对彩度。实测 L81 S20 |
| `--color-cyan-74-a30` | `--color-cyan-74-s77-a30-glow-ui` | `rgba(137, 207, 240, 0.3)` | 透明度沿用 `-a30`，插在彩度后面、功能前面 |

透明度只有需要时才写，形式是 `-a30`，30 表示 30% 不透明。不需要透明就不写这一截。

旧名字先留在 `tokens.css`。上表是按新公式应该叫什么，不是这次就去改名。有两条旧名和实测对不上（`lime-94`、`orange-76`），真改名时以实测的明度和彩度为准，不把旧数字抄进新名字。

## 3. 字体

形式：`--font-类型-粗细-大小-功能-ui`

粗细只写数字。现有令牌里 400 曾叫 regular、700 曾叫 bold，那些词不再进入名字。

| 只许这些粗细 | 旧名，仅供对照，不写入新令牌 |
|---|---|
| `400` | regular |
| `500` | medium |
| `600` | semibold |
| `700` | bold |
| `800` | heavy |

| 字体类型，只许这些 | 对应现在的字体栈 | 功能，只许这些 |
|---|---|---|
| `sans` | `--font-body`，App Sans | `body` 正文 |
| `hand` | `--font-hand`，App Hand | `title` 标题 |
| `mono` | `--font-mono` | `number` 数字 |
| `brand` | `--font-brand`，App Brand | `code` 等宽代码 |
| `num` | App Num，现在嵌在 `--font-card-number` 里 | 不把 body、title 写进类型。类型是哪一套字，功能是用在哪 |

大小写像素数，不写 xs、sm。现在 `--font-size-xs`、`--font-size-sm`、`--font-size-md` 都是 16px，`--font-size-lg` 是 20px，`--font-size-xl` 是 24px。用名字档位会把不同功能写成同一个大小。

| 现在混在一起的名字 | 拆开后 |
|---|---|
| `--font-body` 同时表示「无衬线」和「正文」 | `--font-sans-400-16-body-ui` |
| `--font-card-title` 已与正文同用无衬线栈 | `--font-sans-700-20-title-ui` |
| `--font-card-number` 已与正文同用无衬线栈 | `--font-sans-700-32-number-ui` |
| `--font-mono` | `--font-mono-400-16-code-ui` |
| `--font-brand` | `--font-brand-400-32-title-ui` |

大小这一列里的 16、20、32 是对上现有字号档，不是新规定的唯一字号。同一套字可以有多条不同大小，功能不同就必须是不同的名字。

## 4. 和别的系统拼在一起时

前面各段可以相同，只换最后一段。这样不会出现同名不同义。

| 系统 | 最后一段 | 例子 |
|---|---|---|
| 本站界面 | `ui` | `--color-cyan-74-s77-glow-ui` |
| 插画上色，以后再加 | `paint` | `--color-orange-81-s20-shade-paint` |
| 游戏特效，以后再加 | `fx` | `--color-yellow-94-s100-core-fx` |

`glow` 只描述「外缘发光这块颜色」，它是界面用还是特效用，看最后一段。`shade` 只表示更暗的一块颜色，不表示投影；投影仍是已经占用的 `--shadow-*`。

## 5. 现在还不能直接当代码用

- 颜色原子的门禁只接受 `--color-色相-两位`，后面最多接 `-s两位` 和 `-a两位`。`-bg-ui` 这种功能段和场景段加上去会被判命名不合法。要落地得先改 `frontend/tests/check-style-gates.mjs`，这属于改校验规则。
- 字体的真名仍只允许出现在 `fonts.css`、`tokens.css`、`chartFont.ts`。新令牌只写类型词（`sans`、`hand`），不写 App Sans 这类字体族名。
