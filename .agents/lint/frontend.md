# 前端代码

| 门禁 | 查什么 | 范围 | 结果 |
|---|---|---|---|
| eslint | 推荐规则、Vue essential、HTTP 出口 | `frontend/src/` | 阻塞，CI frontend |
| vue-tsc | 类型 | `frontend/tsconfig.json` | 阻塞，CI frontend |
| prettier | 格式 | `src/**/*.{vue,js,css}` | 阻塞，CI frontend |
| prettier-ts | 格式 | `src/**/*.ts` | 阻塞，CI frontend |
| vitest | 执行单元测试 | `frontend/tests/<模块>/<优先级>/` | 阻塞，CI frontend |
| vite-build | 能产出 dist | 当前 Vite 配置 | 阻塞，CI frontend |
| bundle-budget | 四项 gzip 预算 | `frontend/dist` | 阻塞，CI frontend |
| vue-file-size | `.vue` 不超过 500 行 | `frontend/src/**/*.vue` | 阻塞，CI python |
| mock-data | 内联假列表 | `frontend/src/modules/**/*.vue` | 阻塞，CI python |
| cred-frontend | 字面量凭据 | `frontend/src` 的 js / vue / ts | 阻塞，CI frontend |
| inline-style | `<style>` 超过 120 行 | `frontend/src/modules/**/*.vue` | 只打印，仅本地 |

ESLint 禁止直接 import `axios`、`ky`、`got`、`superagent`，也禁止 `fetch`、`XMLHttpRequest`、`sendBeacon`。豁免只有 `src/shared/api-client.ts` 和 `src/shared/api-auth-interceptors.ts`。`src/auto-imports.d.ts`、`src/components.d.ts` 不查。

Prettier 在 `frontend/` 下跑。两份生成的 `.d.ts` 由 `.prettierignore` 排除。

Vitest 的项目清单由 `frontend/vite.config.js` 扫描，文件匹配 `*.{test,spec}.{js,ts}`。

体积按 gzip 9 级计算。入口 JS 含 `index.html` 的 script，也含 `modulepreload` / `preload`。预算是入口 JS 147 KB、入口 CSS 61 KB、最大 JS chunk 214 KB、JS 总量 632 KB。没有 dist 时脚本会先构建。

`vue-file-size` 的白名单是 `utils/frontend-whitelist.json`，现有 13 个文件。扫描时也会看到 `backend/apps` 里超过 400 行的 Python，但只用 `.vue` 结果判定，Python 超标不失败。

`mock-data` 只匹配 `ref([{ ... id:` 这种写法。

`cred-frontend` 匹配长度不少于 8 的凭据字面量，跳过文件名含 `.test.` 的文件。

`inline-style` 命中后仍返回通过，汇总恒为 PASS。
