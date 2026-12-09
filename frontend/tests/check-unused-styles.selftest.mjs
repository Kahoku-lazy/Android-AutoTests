import { execFileSync } from "node:child_process"
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { fileURLToPath } from "node:url"

const GATE = fileURLToPath(new URL("./check-unused-styles.mjs", import.meta.url))
const CLEAN_EXCEPTIONS = {
  orphanCss: [],
  zeroRefComponents: [],
  unusedClasses: [],
  moduleTagClasses: [],
}

function fixture(files, exceptions = CLEAN_EXCEPTIONS) {
  const root = mkdtempSync(join(tmpdir(), "unused-styles-"))
  const src = join(root, "src")
  mkdirSync(src, { recursive: true })
  for (const [path, content] of Object.entries(files)) {
    const full = join(src, path)
    mkdirSync(join(full, ".."), { recursive: true })
    writeFileSync(full, content, "utf8")
  }
  const exceptionsPath = join(root, "style-exceptions.json")
  writeFileSync(exceptionsPath, JSON.stringify(exceptions), "utf8")
  return { root, src, exceptionsPath }
}

function run(files, exceptions) {
  const { root, src, exceptionsPath } = fixture(files, exceptions)
  try {
    execFileSync(process.execPath, [GATE], {
      env: {
        ...process.env,
        UNUSED_STYLES_SRC: src,
        UNUSED_STYLES_EXCEPTIONS: exceptionsPath,
      },
      stdio: "pipe",
    })
    return { status: 0, stderr: "" }
  } catch (error) {
    return { status: error.status ?? 1, stderr: String(error.stderr || "") }
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}

const base = {
  "main.ts": 'import "./a.css"\nimport Comp from "./Comp.vue"\n',
  "a.css": ".used { color: var(--ink); }\n",
  "Comp.vue": '<template><div class="used" /></template>\n',
}

const cases = [
  ["clean", base, CLEAN_EXCEPTIONS, 0],
  ["orphan css", { ...base, "orphan.css": ".orphan {}\n" }, CLEAN_EXCEPTIONS, 1],
  ["zero ref", { ...base, "Unused.vue": "<template><div /></template>\n" }, CLEAN_EXCEPTIONS, 1],
  [
    "private tag",
    {
      ...base,
      "main.ts": 'import "./a.css"\nimport Comp from "./Comp.vue"\nimport Panel from "./modules/x/Panel.vue"\n',
      "modules/x/Panel.vue":
        '<template><span class="private-chip">x</span></template>\n<style>.private-chip { color: var(--ink); }</style>\n',
    },
    CLEAN_EXCEPTIONS,
    1,
  ],
  [
    "allowlisted tag",
    {
      ...base,
      "main.ts": 'import "./a.css"\nimport Comp from "./Comp.vue"\nimport Panel from "./modules/x/Panel.vue"\n',
      "modules/x/Panel.vue":
        '<template><span class="private-chip">x</span></template>\n<style>.private-chip { color: var(--ink); }</style>\n',
    },
    { ...CLEAN_EXCEPTIONS, moduleTagClasses: ["private-chip"] },
    0,
  ],
]

let failed = 0
for (const [name, files, exceptions, expected] of cases) {
  const result = run(files, exceptions)
  const markerOk = expected === 0 || result.stderr.includes("[unused-styles] 失败")
  if (result.status !== expected || !markerOk) {
    failed += 1
    console.error(
      `[unused-styles selftest] ${name}: expected ${expected}, got ${result.status}`,
    )
  } else {
    console.log(`[unused-styles selftest] ${name}: ${result.status}`)
  }
}
if (failed) process.exit(1)
console.log(`[unused-styles selftest] 通过：${cases.length} 个夹具`)
