# HarmonyOS Sans SC · 本地网页字体

平台主字体：全站 UI 文字由它承载（正文、表格、表单、按钮、标题、侧栏），替代原「手写体栈 + 系统黑体兜底」的默认位。

本目录放的是**由华为官方发行包无损转码而来的 woff2**：只做容器格式转换（TTF → WOFF2），**不裁字形、不切片、不改任何字体表**。官方原包 TTF 不入库，转码后可解压还原出与官方包一致的 `glyf` / `loca` / `cmap` / `name` / `OS/2` 等表。

## 版本与来源

| 项 | 值 |
|---|---|
| 字体 | HarmonyOS Sans SC |
| 版本 | Version 2.400（`name` 表 Version 2.400） |
| 文件 | `HarmonyOS_SansSC_Regular.woff2` / `_Semibold.woff2` / `_Bold.woff2` |
| 版权方 | Copyright 2021-2025 Huawei Device Co., Ltd. |
| 授权 | HarmonyOS Sans Fonts License Agreement（免费商用；见下方「许可条件」），全文见同目录 `LICENSE_Fonts` |
| 来源 | 华为官方发行包 `https://developer.huawei.com/images/download/next/HarmonyOS-Sans-v2.zip`（解压路径 `HarmonyOS Sans/HarmonyOS_SansSC/`） |

## 本目录结构

```
HarmonyOS_SansSC_Regular.woff2      400 · 4.31MB（源 TTF 8.09MB，53.3%）
HarmonyOS_SansSC_Semibold.woff2     600 · 4.40MB（源 TTF 8.02MB，54.8%）
HarmonyOS_SansSC_Bold.woff2         700 · 4.41MB（源 TTF 7.99MB，55.2%）
LICENSE_Fonts                       华为 HarmonyOS Sans 字体许可原文
```

三档合计 **13.12MB**（源 TTF 合计 24.10MB）。只带 400 / 600 / 700 三档：平台字重令牌里 500 与 800 的消费点极少，由浏览器就近匹配到 400 / 700 或按 `font-synthesis: weight` 合成。

`@font-face` 不在本目录，统一登记在 `frontend/public/fonts/fonts.css` 的别名 `App Sans` 下（400 / 600 / 700 三条 `src` 指向本目录的 woff2）。

## 使用方式

1. `frontend/index.html` 的 `<head>` 挂唯一的字体声明文件：

   ```html
   <link rel="stylesheet" href="/fonts/fonts.css" />
   ```

2. `frontend/src/shared/styles/tokens.css` 只引用别名：

   ```css
   --font-body: "App Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", system-ui, sans-serif;
   ```

族名 `App Sans` 是与资产解耦的登记名：换字体只改 `fonts.css` 的 `src`，`tokens.css` 与组件不用动。`@font-face` 里已显式声明 400/600/700，官方 Semibold 文件内部族名是 `HarmonyOS Sans SC Semibold`，不靠内部名匹配。

手写体栈（乐米小奶泡体 + 乐米拾光手札体）已退为**装饰位** `--font-hand`（别名 `App Hand`），只喂卡片标题 `--font-card-title`，不再出现在 `--font-body` 链里。

## 许可条件与合规

华为 `HarmonyOS Sans Fonts License Agreement` 的四条硬条件，以及本仓的对应做法：

| 协议条款 | 本仓做法 |
|---|---|
| ① 软件内须显著声明使用了 HarmonyOS Sans | 登录页页脚显示「字体 HarmonyOS Sans SC」（`views/LoginView.vue`） |
| ② 不得修改字体或其组件 | 只做**容器格式转换（TTF→woff2）**，字形与字体表数据未改动；不裁字形、不切片、不改表。转码后用 `fontTools` 逐字形比对轮廓与 `hmtx`、逐表比对 `cmap` / `name` / `OS/2` / `maxp` / `hhea` / `post`，全部一致才落盘 |
| ③ 不得把字体单独再分发/售卖；随软件分发可以 | 字体只随平台 `public/` 分发，未单独提供下载入口 |
| ④ 副本须保留版权声明与协议 | 字体内嵌版权字符串保留；`LICENSE_Fonts` 随目录入库、随 `dist` 发布 |

> ②的解读：woff2 是 W3C 定义的无损容器，解压后的字体与官方包等价，不构成「修改字体或其组件」。这一解读由需求方确认后记录在此；官方原包 TTF 始终不入库，仓库里只有转换副本。

## 体积与加载

| 口径 | 大小 |
|---|---|
| 三档 woff2 合计 | 13.12MB（4.31 / 4.40 / 4.41） |
| 源 TTF 合计（不入库） | 24.10MB（8.09 / 8.02 / 7.99） |
| CSS | `public/fonts/fonts.css` 里的 3 条 `App Sans` `@font-face`（全站唯一声明文件，约 2KB） |
| 首屏字体请求 | 页面用到的字重各一次：通常 400+600+700 三档全下（约 13MB），之后走浏览器缓存 |

woff2 自带压缩，HTTP `gzip` 不再有收益（改前 TTF 经 `GZipMiddleware` 后约 16.2MB，改后 13.12MB）。`font-display: swap` 保证字体未就绪时先显示回退字，不白屏。这份 CSS 与字体是 `public/` 静态资产，不计入 `frontend/bundle-budgets.json` 的 `entry_css_kb`（那里只量 `dist/assets/*.css`），但评估首屏性能时要算进去。

## 升级 / 重建

字体已入库，日常开发与 CI **不需要**任何网络动作：`npm run dev` / `npm run build` 前的 `tests/check-fonts.mjs` 只校验三档 woff2 是否就位，缺一即构建失败并打印重建指令。

需要换版本或重建时：

```bash
python -m utils.fetch_fonts --force
```

该工具会下载官方发行包 → 解 TTF 到 `temps/fonts-src/` → 转 woff2 → 覆盖本目录，并逐字形校验后再落盘（校验不过不会破坏已入库文件）。依赖 `fonttools[woff]`（含 `brotli`），缺失时只打印提示、退出码为 0。

转码用 `brotli` quality 9（比默认 11 大约 4%，但单档从约 12 分钟降到约 2 分钟），三档合计耗时约 10 分钟。手工方式：把官方包里的三档 TTF 放进 `temps/fonts-src/` 后执行同一命令。

## 为什么放 `public/` 而不是 `src/`

字体是静态资产，走 `public/` 由 Vite 原样拷贝到 `dist`，开发态与生产态同一路径 `/fonts/harmonyos-sans/…`，也不会被 Vite 重命名或内联。
