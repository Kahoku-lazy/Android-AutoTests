<script setup lang="ts">
import { computed, ref } from "vue"
import { useDashboardView, toMillions } from "./DashboardView.logic"
import { useAuthUser } from "@/shared/composables/useAuthUser"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import StatsAppCard from "./components/StatsCard.vue"
import AppCard from "@/shared/components/AppCard.vue"
import { formatSignificant } from "@/shared/animations"
import TrendBarChart from "./components/TrendBarChart.vue"
import ModelLineChart from "./components/ModelLineChart.vue"
import TodayUsageChart from "./components/TodayUsageChart.vue"
import { useMidnightRefresh } from "./composables/useMidnightRefresh"
import TaskResultPanel from "./components/TaskResultPanel.vue"
import ActivityTimeline from "./components/ActivityTimeline.vue"
import PartNumber from "./components/PartNumber.vue"
import {
  IconDevice,
  IconPlay,
  IconBrain,
  IconClock,
  IconAlertCircle,
  IconLayers,
  IconMonitor,
  IconTrendingUp,
  IconActivity,
} from "@/shared/icons/index"

const {
  loading,
  error,
  PAGE_HEADER,
  stats,
  executionChart,
  executionSummary,
  aiTokenChart,
  recentTasks,
  lastUpdated,
  systemStatus,
  activities,
  loadData,
  refreshData,
  caseProjectCards,
  todayUsageSeries,
} = useDashboardView()

const { isOperator } = useAuthUser()
const currency = ref<"CNY" | "USD">("CNY")
const fx = computed(() => Number(stats.value.aiUsage.displayFx.usdCny) || 6.7132)

function money(cny: number): string {
  if (currency.value === "USD") return formatSignificant(cny / fx.value, 3)
  return formatSignificant(cny, 3)
}

function moneyUnit(): string {
  return currency.value === "USD" ? "美元" : "元"
}

const modelSeries = computed(() => {
  const rows = aiTokenChart.value.byModel
  if (currency.value === "CNY") return rows
  return rows.map((row) => ({ ...row, cost: row.cost.map((value) => value / fx.value) }))
})

useMidnightRefresh(refreshData)
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell dashboard-workbench">
    <WorkbenchHeader
      :title="PAGE_HEADER.title"
      :subtitle="PAGE_HEADER.subtitle"
      :icon="PAGE_HEADER.icon"
      :icon-gradient="PAGE_HEADER.iconGradient"
    />

    <ErrorState v-if="error" :message="error" @retry="loadData" />

    <div class="doc-body">
      <section class="doc-section doc-section--board ch-ops">
        <header class="chapter-head">
          <div class="chapter-head__left">
            <div class="chapter-mark"><IconMonitor :size="16" /></div>
            <div>
              <h3 class="chapter-title"><span class="marker">平台概览</span></h3>
            </div>
          </div>
          <div class="chip-row">
            <span class="chip chip--teal"
              >用例 <b>{{ stats.cases.total }}</b></span
            >
          </div>
        </header>
        <div class="dashboard__stats-grid">
          <StatsAppCard
            label="在线设备"
            :value="stats.devices.online"
            color="sage"
            path="/devices"
            :loading="loading"
          >
            <template #icon><IconDevice :size="15" /></template>
          </StatsAppCard>
          <StatsAppCard
            label="平台助手"
            :value="stats.assistants.total"
            color="gray"
            path="/ai-assistant"
            :loading="loading"
          >
            <template #icon><IconBrain :size="15" /></template>
          </StatsAppCard>
          <StatsAppCard
            label="工作流"
            :value="stats.workflows.total"
            color="gray"
            path="/ai-assistant"
            :loading="loading"
          >
            <template #icon><IconLayers :size="15" /></template>
          </StatsAppCard>
          <StatsAppCard
            label="运行中任务"
            :value="stats.runs.active"
            color="rose"
            path="/tasks"
            :loading="loading"
            :live="stats.runs.active > 0"
          >
            <template #icon><IconPlay :size="15" /></template>
          </StatsAppCard>
          <StatsAppCard
            label="任务数量"
            :value="stats.aiUsage.taskCount.total"
            color="gray"
            path="/tasks"
            :loading="loading"
          >
            <template #icon><IconBrain :size="15" /></template>
          </StatsAppCard>
        </div>

        <div v-if="isOperator && stats.ops" class="overview-assets">
          <div class="subhead">运营配置 <span class="subhead__tag">Ops</span></div>
          <div class="dashboard__stats-grid">
            <StatsAppCard
              label="用户管理"
              :value="stats.ops.users"
              color="gray"
              path="/ops/users"
              :loading="loading"
            >
              <template #icon><IconMonitor :size="15" /></template>
            </StatsAppCard>
            <StatsAppCard
              label="模型配置"
              :value="stats.ops.models"
              color="gray"
              path="/ops/model-configs"
              :loading="loading"
            >
              <template #icon><IconLayers :size="15" /></template>
            </StatsAppCard>
          </div>
        </div>

        <div class="overview-assets">
          <div class="subhead">测试用例 <span class="subhead__tag">Cases</span></div>
          <div v-if="caseProjectCards.length" class="dashboard__stats-grid">
            <StatsAppCard
              v-for="item in caseProjectCards"
              :key="item.projectId"
              :label="item.name"
              :value="item.total"
              :color="item.color"
              :path="item.path"
              :loading="loading"
            >
              <template #icon>
                <IconLayers :size="15" />
              </template>
            </StatsAppCard>
          </div>
          <div v-else-if="!loading" class="cases-empty">
            <p class="cases-empty__text">暂无用例项目</p>
            <RouterLink class="cases-empty__link" to="/cases">前往用例管理创建</RouterLink>
          </div>
        </div>
      </section>

      <section class="doc-section doc-section--board ch-ai">
        <header class="chapter-head">
          <div class="chapter-head__left">
            <div class="chapter-mark"><IconBrain :size="16" /></div>
            <div>
              <h3 class="chapter-title"><span class="marker">AI 用量</span></h3>
            </div>
          </div>
        </header>
        <div class="ch-ai__body ch-ai__body--solo">
          <AppCard
            class="part-card ai-bill"
            :pin="false"
            :style="{ '--part-accent': 'var(--c-case)' }"
          >
            <div class="part-card__head">
              <PartNumber value="00" />
              <h4 class="part-card__title">平台账单</h4>
              <button
                type="button"
                class="part-card__stamp"
                @click="currency = currency === 'CNY' ? 'USD' : 'CNY'"
              >
                {{ currency === "CNY" ? "人民币" : "美元" }}
              </button>
            </div>
            <SkeletonCard v-if="loading" />
            <template v-else>
              <div class="part-card__hero">
                <span class="part-card__hero-label">缓存命中率</span>
                <strong class="part-card__hero-value"
                  >{{ stats.aiUsage.cacheHitRate.total.toFixed(1) }}<em>%</em></strong
                >
              </div>
              <div class="part-card__row">
                <div class="part-card__cell">
                  <span>当天用量</span>
                  <b>{{ toMillions(stats.aiUsage.totalTokens.today).toFixed(2) }}<em>M</em></b>
                </div>
                <div class="part-card__cell">
                  <span>当天费用</span>
                  <b
                    >{{ money(stats.aiUsage.deepseekCost.today)
                    }}<em class="part-card__currency">{{ moneyUnit() }}</em></b
                  >
                </div>
              </div>
              <div class="part-card__row">
                <div class="part-card__cell">
                  <span>总用量</span>
                  <b>{{ toMillions(stats.aiUsage.totalTokens.total).toFixed(2) }}<em>M</em></b>
                </div>
                <div class="part-card__cell">
                  <span>总费用</span>
                  <b
                    >{{ money(stats.aiUsage.deepseekCost.total)
                    }}<em class="part-card__currency">{{ moneyUnit() }}</em></b
                  >
                </div>
              </div>
            </template>
          </AppCard>
        </div>

        <div class="ai-usage-trends">
          <div class="subhead">用量趋势 <span class="subhead__tag">Usage</span></div>
          <div class="dashboard__trends dashboard__trends--pair">
            <AppCard class="trends-chart-card" :seed="2">
              <div class="trends-tasks-card__title">近 7 日 Token 与费用</div>
              <ModelLineChart
                v-if="modelSeries.length"
                :labels="aiTokenChart.labels"
                :series="modelSeries"
                :unit="moneyUnit()"
              />
              <p v-else class="usage-empty">暂无用量</p>
            </AppCard>
            <AppCard class="trends-chart-card" :seed="3">
              <div class="trends-tasks-card__title">今日 Token 与费用</div>
              <TodayUsageChart :series="todayUsageSeries" />
            </AppCard>
          </div>
        </div>
      </section>

      <section class="doc-section doc-section--board ch-trend">
        <header class="chapter-head">
          <div class="chapter-head__left">
            <div class="chapter-mark"><IconActivity :size="16" /></div>
            <div>
              <h3 class="chapter-title"><span class="marker">趋势与动态</span></h3>
            </div>
          </div>
        </header>

        <div class="dashboard__trends">
          <AppCard class="trends-chart-card" :seed="0">
            <div class="trends-tasks-card__title">助手任务卡</div>
            <TrendBarChart :chart="executionChart" />
          </AppCard>
          <AppCard class="trends-tasks-card" :seed="1">
            <div class="trends-tasks-card__title">任务执行结果</div>
            <TaskResultPanel :tasks="recentTasks" :summary="executionSummary" />
          </AppCard>
        </div>

        <div class="subhead">最近动态 <span class="subhead__tag">Activity</span></div>
        <ActivityTimeline :items="activities" />
      </section>
    </div>
    <footer class="dashboard__footer">
      <div class="dashboard__footer-item">
        <IconClock :size="14" />
        <span>最近更新: {{ lastUpdated || "暂无数据" }}</span>
      </div>
      <div class="dashboard__footer-item">
        <IconAlertCircle :size="14" />
        <span>系统状态: {{ systemStatus === "normal" ? "正常运行" : "无设备连接" }}</span>
      </div>
    </footer>
  </div>
</template>

<style src="./DashboardView.style.css" scoped></style>
