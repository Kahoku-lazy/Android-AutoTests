<script setup lang="ts">
import { computed, ref } from "vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import FilterTabs from "@/shared/components/FilterTabs.vue"
import WifiPortPanel from "./components/WifiPortPanel.vue"
import LogKeywordPanel from "./components/LogKeywordPanel.vue"
import { useAuthUser } from "@/shared/composables/useAuthUser"
import {
  SERIAL_LOG_DEFAULT_TAB,
  SERIAL_LOG_PAGE_ICON,
  SERIAL_LOG_PAGE_SUBTITLE,
  SERIAL_LOG_PAGE_TITLE,
  SERIAL_LOG_TABS,
} from "./constants"

const { isSuperuser } = useAuthUser()

const activeTab = ref<string>(SERIAL_LOG_DEFAULT_TAB)
const tabs = computed(() =>
  SERIAL_LOG_TABS.map((tab) => ({ ...tab, panelId: `sl-panel-${tab.key}` })),
)
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell serial-log-workbench">
    <WorkbenchHeader
      :title="SERIAL_LOG_PAGE_TITLE"
      :subtitle="SERIAL_LOG_PAGE_SUBTITLE"
      :icon="SERIAL_LOG_PAGE_ICON"
      icon-gradient="linear-gradient(135deg,var(--c-device),var(--app-status-purple))"
    />

    <div class="doc-body">
      <section class="serial-log-section" data-testid="serial-log-page">
        <div class="serial-log-section__head">
          <FilterTabs
            v-model="activeTab"
            :tabs="tabs"
            variant="boxed"
            semantics="tabs"
            accent="var(--c-workflow)"
          />
        </div>
        <div
          :id="`sl-panel-${activeTab}`"
          class="serial-log-section__body"
          role="tabpanel"
          :aria-label="tabs.find((tab) => tab.key === activeTab)?.label"
        >
          <WifiPortPanel v-if="activeTab === 'ports'" :can-manage="isSuperuser" />
          <LogKeywordPanel v-else :can-manage="isSuperuser" />
        </div>
      </section>
    </div>
  </div>
</template>

<style src="./index.style.css" scoped></style>
