<script setup lang="ts">
import { ref, computed, onMounted, nextTick, watch } from "vue"
import { staggerReveal } from "@/shared/animations"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"
import NoticeDialog from "@/shared/components/patterns/NoticeDialog.vue"
import ActivityStatusPill from "./ActivityStatusPill.vue"
import { fetchRecentActivities } from "../api"
import type { ActivityItem } from "@/shared/types/dashboard"

const BOARD_LIMIT = 10

const HISTORY_PAGE = 50

const props = withDefaults(defineProps<{ items?: ActivityItem[] }>(), {
  items: () => [],
})

const listRef = ref<HTMLElement | null>(null)

const boardItems = computed(() => props.items.slice(0, BOARD_LIMIT))

async function revealItems() {
  await nextTick()
  if (!listRef.value) return
  const children = listRef.value.querySelectorAll(".timeline-item")
  if (children.length) staggerReveal(children, 100, 0.95)
}

onMounted(revealItems)
watch(() => boardItems.value.length, revealItems)

const historyOpen = ref(false)
const historyItems = ref<ActivityItem[]>([])
const historyOffset = ref(BOARD_LIMIT)
const historyLoading = ref(false)
const historyError = ref<string | null>(null)
const historyHasMore = ref(false)

let historyReqSeq = 0

async function loadHistoryPage(reset: boolean) {
  const seq = ++historyReqSeq
  historyLoading.value = true
  historyError.value = null
  try {
    const offset = reset ? BOARD_LIMIT : historyOffset.value
    const res = await fetchRecentActivities({ offset, limit: HISTORY_PAGE })
    if (seq !== historyReqSeq) return
    const body = res.data
    if (!body?.status) {
      historyError.value = body?.message || "历史活动加载失败"
      if (reset) historyItems.value = []
      historyHasMore.value = false
      return
    }
    const page = body.data || []
    historyItems.value = reset ? page : [...historyItems.value, ...page]
    historyOffset.value = offset + page.length
    historyHasMore.value = page.length >= HISTORY_PAGE
  } catch {
    if (seq !== historyReqSeq) return
    historyError.value = "历史活动加载失败，请稍后重试"
    if (reset) historyItems.value = []
    historyHasMore.value = false
  } finally {
    if (seq === historyReqSeq) historyLoading.value = false
  }
}

async function openHistory() {
  historyOpen.value = true
  historyItems.value = []
  historyOffset.value = BOARD_LIMIT
  historyHasMore.value = false
  await loadHistoryPage(true)
}

function loadMoreHistory() {
  if (historyLoading.value || !historyHasMore.value) return
  void loadHistoryPage(false)
}
</script>

<template>
  <div class="activity-timeline">
    <div class="timeline__head">
      <h3 class="timeline__title">最近活动</h3>
      <DoodleBtn tone="paper" type="button" @click="openHistory">查看历史</DoodleBtn>
    </div>

    <div ref="listRef" class="timeline__list">
      <div
        v-for="(item, i) in boardItems"
        :key="i"
        class="timeline-item"
        :class="'timeline-item--' + (item.type || 'info')"
      >
        <div class="timeline-item__content">
          <div class="timeline-item__header">
            <span class="timeline-item__time">{{ item.time }}</span>
            <div class="timeline-item__dot">
              <div class="timeline-item__dot-inner"></div>
            </div>
            <span class="timeline-item__action">{{ item.action }}</span>
            <ActivityStatusPill :status="item.status" />
          </div>
          <p v-if="item.detail" class="timeline-item__detail">{{ item.detail }}</p>
          <div v-if="item.tags" class="timeline-item__tags">
            <span v-for="(tag, ti) in item.tags" :key="ti" class="timeline-item__tag">{{
              tag
            }}</span>
          </div>
        </div>
      </div>

      <div v-if="!boardItems.length" class="timeline__empty">
        <p>暂无活动记录</p>
      </div>
    </div>

    <NoticeDialog v-model="historyOpen" title="活动历史">
      <div v-if="historyError" class="timeline-history__error">{{ historyError }}</div>
      <div v-else-if="!historyItems.length && !historyLoading" class="timeline-history__empty">
        没有更多历史记录
      </div>
      <ul v-else class="timeline-history__list">
        <li
          v-for="(item, i) in historyItems"
          :key="i"
          class="timeline-history__row"
          :class="'timeline-item--' + (item.type || 'info')"
        >
          <span class="timeline-history__time">{{ item.time }}</span>
          <span class="timeline-history__action">{{ item.action }}</span>
          <ActivityStatusPill :status="item.status" />
          <p v-if="item.detail" class="timeline-history__detail">{{ item.detail }}</p>
        </li>
      </ul>
      <div v-if="historyLoading" class="timeline-history__loading">加载中…</div>
      <template #footer>
        <DoodleBtn
          v-if="historyHasMore"
          tone="paper"
          type="button"
          :disabled="historyLoading"
          @click="loadMoreHistory"
        >
          加载更多
        </DoodleBtn>
        <DoodleBtn tone="paper" type="button" @click="historyOpen = false">关闭</DoodleBtn>
      </template>
    </NoticeDialog>
  </div>
</template>

<style scoped>
.activity-timeline {
  display: flex;
  flex-direction: column;
  margin-top: var(--app-space-lg);
}

.timeline__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--app-space-md);
  margin: 0 0 var(--app-space-md);
}

.timeline__title {
  font-family: var(--app-font-card-title);
  font-size: var(--dash-title);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-text-primary);
  margin: 0;
}

.timeline__list {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  padding-right: var(--app-space-sm);
}

.timeline__empty {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--app-text-secondary);
  font-size: var(--dash-text);
}

.timeline-item {
  position: relative;
  padding-left: 0;
  padding-bottom: var(--app-space-lg);
  opacity: 0;
}

.timeline-item:last-child {
  padding-bottom: 0;
}

.timeline-item__dot {
  flex: none;
  margin-left: calc(var(--app-space-sm) + var(--app-space-xs));
  margin-right: var(--app-space-sm);
  width: var(--px-14);
  height: var(--px-14);
  border-radius: 50%;
  border: var(--size-stroke-base) solid var(--app-timeline-dot);
  background: var(--app-bg-card);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: var(--z-base);
}

.timeline-item--run .timeline-item__dot {
  border-color: var(--app-status-purple);
}

.timeline-item__dot-inner {
  width: var(--px-5);
  height: var(--px-5);
  border-radius: 50%;
  background: var(--app-timeline-dot);
}
.timeline-item--run .timeline-item__dot-inner {
  background: var(--app-status-purple);
}

.timeline-item__content {
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
}

.timeline-item__header {
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: var(--app-space-sm);
}

.timeline-item__action {
  font-family: var(--app-font);
  font-size: var(--app-size-md);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-text-primary);
}

.timeline-item__time {
  position: relative;
  font-size: var(--dash-meta);
  font-weight: var(--app-font-weight-regular);
  color: var(--app-text-secondary);
  flex-shrink: 0;
  font-variant-numeric: tabular-nums;
}

.timeline__head :deep(.doodle-btn) {
  font-family: var(--app-font-card-title);
  font-size: var(--app-size-18);
}

.timeline-item__detail {
  font-size: var(--dash-text);
  color: var(--app-text-secondary);
  margin: 0;
  line-height: var(--app-line-height-normal);
}

.timeline-item__tags {
  display: flex;
  gap: var(--app-space-6);
  flex-wrap: wrap;
}

.timeline-item__tag {
  font-size: var(--dash-meta);
  padding: var(--app-space-2) var(--app-space-sm);
  border-radius: var(--app-radius-pill);
  background: var(--app-bg-subtle);
  border: var(--size-stroke-hairline) solid var(--app-border-light);
  color: var(--app-text-secondary);
  font-weight: var(--app-font-weight-semibold);
}

.timeline-history__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: var(--app-space-sm);
  max-height: 60vh;
  overflow-y: auto;
}

.timeline-history__row {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: var(--app-space-xs) var(--app-space-md);
  padding: var(--app-space-sm) 0;
  border-bottom: var(--size-stroke-hairline) solid color-mix(in srgb, var(--ink) 8%, transparent);
}

.timeline-history__action {
  font-size: var(--dash-text);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-text-primary);
}

.timeline-history__time {
  font-size: var(--dash-meta);
  color: var(--app-text-secondary);
  font-variant-numeric: tabular-nums;
}

.timeline-history__detail {
  grid-column: 1 / -1;
  margin: 0;
  font-size: var(--dash-text);
  color: var(--app-text-secondary);
}

.timeline-history__empty,
.timeline-history__error,
.timeline-history__loading {
  font-size: var(--dash-meta);
  color: var(--app-text-secondary);
  text-align: center;
  padding: var(--app-space-lg) 0;
}

.timeline-history__error {
  color: var(--app-status-danger);
}
</style>
