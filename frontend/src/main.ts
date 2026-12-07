import { createApp } from "vue"
import { createIcons } from "lucide"
import { lucideIconSubset } from "./shared/icons/lucide-registry"
import App from "./App.vue"
import router from "./router"

import "element-plus/dist/index.css"
import "./shared/styles/tokens.css"
import "./shared/styles/tokens/backdrop.css"
import "./shared/styles/tokens/sidebar.css"
import "./shared/styles/tokens/ai-assistant.css"
import "./shared/styles/tokens/bug-manager.css"
import "./shared/styles/tokens/case-manager.css"
import "./shared/styles/tokens/dashboard.css"
import "./shared/styles/tokens/device-pool.css"
import "./shared/styles/tokens/knowledge-search.css"
import "./shared/styles/tokens/ops-console.css"
import "./shared/styles/tokens/report-generator.css"
import "./shared/styles/tokens/serial-log.css"
import "./shared/styles/tokens/task-list.css"
import "./shared/styles/cards.css"
import "./style.css"
import "./shared/styles/workbench-theme.css"
import "./shared/styles/motion.css"

import "./shared/styles/sketched-kit.css"
import "./shared/styles/controls.css"

declare global {
  interface Window {
    lucide?: { createIcons: () => void }
  }
}

window.lucide = { createIcons: () => createIcons({ icons: lucideIconSubset }) }

const app = createApp(App)
app.use(router)
app.mount("#app")

if (import.meta.env.DEV) {
  void import("./shared/dev/scroll-guard").then(({ installScrollGuard }) =>
    installScrollGuard({ router }),
  )
  void import("./shared/dev/overlay-guard").then(({ installOverlayGuard }) =>
    installOverlayGuard({ router }),
  )
}
