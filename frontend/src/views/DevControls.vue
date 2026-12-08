<script setup lang="ts">
import { ref } from "vue"
import AppTooltip from "@/shared/components/AppTooltip.vue"
import ControlPager from "@/shared/components/controls/ControlPager.vue"
import ControlChip from "@/shared/components/controls/ControlChip.vue"
import ControlSeg from "@/shared/components/controls/ControlSeg.vue"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"

const page = ref(2)
const pageSize = ref(10)
const search = ref("")
const kind = ref("chat")

const sizeItems = [
  { label: "10", value: 10 },
  { label: "20", value: 20 },
  { label: "50", value: 50 },
]
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell">
    <WorkbenchHeader title="控件看板" subtitle="组件池与类池的目录，仅开发环境可见" icon="layout" />
    <div class="doc-body dev-controls">
      <section class="control-block">
        <h3>按键 / Key</h3>
        <div class="row">
          <button type="button" class="control-key">中性</button>
          <button type="button" class="control-key control-key--primary">主操作</button>
          <button type="button" class="control-key control-key--danger">危险</button>
          <button type="button" class="control-key control-key--grey">次要</button>
          <AppTooltip content="编辑">
            <button type="button" class="control-key control-key--icon" aria-label="编辑">
              <svg
                class="control-key__icon"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                aria-hidden="true"
              >
                <path d="M4 20h16M6 16l10-10 4 4L10 20H6z" />
              </svg>
            </button>
          </AppTooltip>
        </div>
      </section>

      <section class="control-block">
        <h3>标签 / Chip</h3>
        <div class="row">
          <ControlChip label="中性" />
          <ControlChip label="成功" tone="success" dot />
          <ControlChip label="警告" tone="warning" dot />
          <ControlChip label="危险" tone="danger" dot />
          <ControlChip label="信息" tone="info" dot />
        </div>
      </section>
      <section class="control-block">
        <h3>输入 / Search · Select</h3>
        <div class="row">
          <div class="control-search dev-width">
            <el-input v-model="search" placeholder="搜索关键字" clearable />
          </div>
          <div class="control-select dev-width">
            <el-select v-model="kind">
              <el-option label="聊天" value="chat" />
              <el-option label="向量" value="embedding" />
            </el-select>
          </div>
        </div>
      </section>

      <section class="control-block">
        <h3>分段 / Seg</h3>
        <ControlSeg v-model="pageSize" :items="sizeItems" aria-label="每页条数" />
      </section>

      <section class="control-block">
        <h3>分页 / Pager</h3>
        <ControlPager
          :page="page"
          :total-pages="5"
          :count="120"
          @change="(value) => (page = value)"
        >
          <template #lead>
            <span class="dev-hint">lead 插槽</span>
          </template>
        </ControlPager>
      </section>
    </div>
  </div>
</template>

<style scoped>
.dev-controls {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-lg);
}

.control-block {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
  padding: var(--app-space-md);
  border: var(--stroke-hairline) solid var(--app-border-subtle);
  background: var(--app-bg-card);
}

.control-block h3 {
  margin: 0;
  font-size: var(--app-size-sm);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-tertiary);
}

.row {
  display: flex;
  align-items: center;
  gap: var(--app-space-sm);
  flex-wrap: wrap;
}

.dev-width {
  width: var(--px-240);
}

.dev-hint {
  font-size: var(--app-size-xs);
  color: var(--app-text-tertiary);
}
</style>
