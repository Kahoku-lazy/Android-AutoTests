<script setup lang="ts">
import { computed } from "vue"
import AppTable from "@/shared/components/AppTable.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlSearch from "@/shared/components/controls/ControlSearch.vue"
import ControlSelect from "@/shared/components/controls/ControlSelect.vue"

import AppTooltip from "@/shared/components/AppTooltip.vue"
import DeviceIdentityCell from "./components/DeviceIdentityCell.vue"
import DeviceStatusCell from "./components/DeviceStatusCell.vue"
import DeviceActionsCell from "./components/DeviceActionsCell.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import DisconnectDialog from "./components/DisconnectDialog.vue"
import NetworkConnectDialog from "./components/NetworkConnectDialog.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import { IconWifi, IconRefresh, IconSearch } from "@/shared/icons/index"
import { useDevicePoolView } from "./DevicePoolView.logic"

const filterOptions = computed(() =>
  filterTabs.value.map((tab) => ({ label: `${tab.label} · ${tab.count}`, value: tab.key })),
)

const {
  scanning,
  loading,
  error,
  devMockEnabled,
  toggleDevMock,
  activeFilter,
  searchKey,
  hasNarrowing,
  filteredDevices,
  pagedDevices,
  pageSize,
  currentPage,
  totalPages,
  disconnectDialog,
  networkDialog,
  currentUser,
  handleRefresh,
  openNetworkDialog,
  handleNetworkConnect,
  cancelNetworkDialog,
  handleRowClick,
  handleLockClick,
  handleRelease,
  openDisconnectDialog,
  handleDisconnectConfirm,
  cancelDisconnectDialog,
  isRowSelected,
  rowClassName,
  formatDateTime,
  formatRelativeTime,
  PAGE_HEADER,
  filterTabs,
  COLUMNS,
  EMPTY_TEXT,
  SEARCH_PLACEHOLDER,
  tableMinHeightPx,
  tableMinWidthPx,
  tableWrapRef,
  onTablePointerDown,
  goPage,
} = useDevicePoolView()
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell device-workbench">
    <WorkbenchHeader
      :title="PAGE_HEADER.title"
      :subtitle="PAGE_HEADER.subtitle"
      :icon="PAGE_HEADER.icon"
      :icon-gradient="PAGE_HEADER.iconGradient"
    />

    <ErrorState v-if="error" :message="error" @retry="handleRefresh" />

    <div v-else class="doc-body">
      <section class="device-section--list">
        <div class="device-toolbar">
          <div class="device-toolbar__right">
            <AppTooltip content="开发调试：注入 60 条模拟设备">
              <div class="dev-mock-toggle">
                <span class="dev-mock-toggle__label">开发调试</span>
                <el-switch :model-value="devMockEnabled" size="small" @change="toggleDevMock" />
              </div>
            </AppTooltip>
            <button type="button" class="control-key" @click="openNetworkDialog">
              <IconWifi :size="16" /> 局域网
            </button>
            <button
              type="button"
              class="control-key control-key--primary"
              :disabled="scanning || loading"
              @click="handleRefresh"
            >
              <IconRefresh :size="16" /> {{ scanning || loading ? "刷新中" : "刷新" }}
            </button>
          </div>
        </div>

        <div class="list-controls">
          <ControlSelect
            v-model="activeFilter"
            width="sm"
            :options="filterOptions"
            placeholder="全部设备"
          />
          <ControlSearch v-model="searchKey" width="sm" :placeholder="SEARCH_PLACEHOLDER">
            <template #prefix>
              <IconSearch :size="14" />
            </template>
          </ControlSearch>
          <ControlPager
            class="control-pager--grow"
            :page="currentPage"
            :total-pages="totalPages"
            :count="filteredDevices.length"
            unit="台"
            @change="goPage"
          />
        </div>

        <div
          ref="tableWrapRef"
          class="device-table-wrapper"
          :style="{
            'minHeight': `${tableMinHeightPx}px`,
            '--device-table-body-rows': String(pageSize),
            '--device-table-min-width': `${tableMinWidthPx}px`,
          }"
          @pointerdown="onTablePointerDown"
        >
          <AppTable
            :columns="COLUMNS"
            :data-source="pagedDevices"
            row-key="serial"
            :striped="true"
            :loading="loading"
            table-layout="fixed"
            empty-text="还没有可用设备"
            accent="var(--c-device)"
            :row-class-name="rowClassName"
            @row-click="handleRowClick"
          >
            <template
              v-for="col in COLUMNS"
              :key="`head-${col.dataIndex}`"
              v-slot:[`header-${col.dataIndex}`]
            >
              <span class="th-ico" aria-hidden="true">{{ col.icon }}</span>{{ col.title }}
            </template>
            <template #cell-device="{ record }">
              <DeviceIdentityCell :device="record" :selected="isRowSelected(record)" />
            </template>
            <template #cell-status="{ record }">
              <DeviceStatusCell :device="record" />
            </template>
            <template #cell-connection_type="{ record }">
              <span
                class="conn-chip"
                :class="record.connection_type === 'WIFI' ? 'conn-chip--wifi' : 'conn-chip--usb'"
                >{{ record.connection_type === "WIFI" ? "Wi‑Fi" : "USB" }}</span
              >
            </template>
            <template #cell-lock_status="{ record }">
              <AppTooltip v-if="record.locked_by" :content="`锁定者: ${record.locked_by}`">
                <ControlChip :label="record.locked_by" tone="warning" dot />
              </AppTooltip>
              <ControlChip v-else label="公开" tone="success" dot />
            </template>
            <template #cell-screen="{ record }">
              <span v-if="record.screen" class="screen-cell">{{ record.screen }}</span>
              <span v-else class="text-muted">—</span>
            </template>
            <template #cell-last_seen="{ record }">
              <div class="time-cell">
                <span class="time-rel">{{ formatRelativeTime(record.last_seen) }}</span>
                <span class="time-abs">接入 {{ formatDateTime(record.connected_at) }}</span>
              </div>
            </template>
            <template #cell-actions="{ record }">
              <DeviceActionsCell
                :device="record"
                :current-user="currentUser"
                @lock="handleLockClick"
                @release="(d) => handleRelease(d.serial)"
                @disconnect="(d) => openDisconnectDialog(d.serial)"
              />
            </template>
            <template #empty>
              <EmptyState
                icon="📱"
                :text="hasNarrowing ? EMPTY_TEXT.noMatch : EMPTY_TEXT.noDevices"
                :hint="hasNarrowing ? EMPTY_TEXT.hintClearSearch : EMPTY_TEXT.hintRefresh"
              />
            </template>
          </AppTable>
        </div>
      </section>
    </div>

    <DisconnectDialog
      v-bind="disconnectDialog"
      @confirm="handleDisconnectConfirm"
      @cancel="cancelDisconnectDialog"
    />
    <NetworkConnectDialog
      :visible="networkDialog.visible"
      :loading="networkDialog.loading"
      @confirm="handleNetworkConnect"
      @cancel="cancelNetworkDialog"
    />
  </div>
</template>

<style src="./DevicePoolView.style.css" scoped></style>
