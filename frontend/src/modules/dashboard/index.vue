<script setup lang="ts">
import { computed, ref, watch } from "vue"
import { useRouter } from "vue-router"
import { useDashboardView } from "./DashboardView.logic"
import { useAuthUser } from "@/shared/composables/useAuthUser"
import WorkbenchHeader from "@/shared/components/WorkbenchHeader.vue"
import ErrorState from "@/shared/components/patterns/ErrorState.vue"
import SkeletonCard from "@/shared/components/patterns/SkeletonCard.vue"
import EmptyState from "@/shared/components/patterns/EmptyState.vue"
import OrdinalMark from "@/shared/components/OrdinalMark.vue"
import StatsAppCard from "./components/StatsCard.vue"
import { formatSignificant } from "@/shared/animations"
import ModelLineChart from "./components/ModelLineChart.vue"
import CategoryBarChart from "./components/CategoryBarChart.vue"
import WorkflowProgressChart from "./components/WorkflowProgressChart.vue"
import ActivityTimeline from "./components/ActivityTimeline.vue"
import { useMidnightRefresh } from "./composables/useMidnightRefresh"
import { tokenParts, type ValueParts } from "./helpers/valueParts"

const {
  loading,
  error,
  PAGE_HEADER,
  stats,
  aiTokenChart,
  activities,
  loadData,
  refreshData,
  caseProjectCards,
  workflowProgress,
} = useDashboardView()

const router = useRouter()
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

function rateParts(value: number): ValueParts {
  return { num: value.toFixed(1), unit: "%" }
}

function costParts(value: number): ValueParts {
  const symbol = currency.value === "USD" ? "$" : "¥"
  return { num: `${symbol}${money(value)}`, unit: "" }
}

const modelCardPath = computed(() => (isOperator.value ? "/ops/model-configs" : ""))

const PROJECTS_PER_PAGE = 6
const casesPage = ref(0)

const casePages = computed(() =>
  Math.max(1, Math.ceil(caseProjectCards.value.length / PROJECTS_PER_PAGE)),
)

const pagedCases = computed(() =>
  caseProjectCards.value.slice(
    casesPage.value * PROJECTS_PER_PAGE,
    (casesPage.value + 1) * PROJECTS_PER_PAGE,
  ),
)

const caseLabels = computed(() => pagedCases.value.map((item) => item.name))
const caseValues = computed(() => pagedCases.value.map((item) => item.total))

watch(casePages, (pages) => {
  if (casesPage.value > pages - 1) casesPage.value = pages - 1
})

function openCaseProject(index: number) {
  const item = pagedCases.value[index]
  if (item) router.push(item.path)
}

const aiCards = computed(() => {
  const usage = stats.value.aiUsage
  return [
    {
      key: "totalTokens",
      name: "总用量",
      accent: "var(--c-ai)",
      total: tokenParts(usage.totalTokens.total),
      today: tokenParts(usage.totalTokens.today),
    },
    {
      key: "cost",
      name: "总费用",
      accent: "var(--c-case)",
      total: costParts(usage.deepseekCost.total),
      today: costParts(usage.deepseekCost.today),
    },
    {
      key: "inputTokens",
      name: "输入 Token",
      accent: "var(--c-workflow)",
      total: tokenParts(usage.inputTokens.total),
      today: tokenParts(usage.inputTokens.today),
    },
    {
      key: "outputTokens",
      name: "输出 Token",
      accent: "var(--c-element)",
      total: tokenParts(usage.outputTokens.total),
      today: tokenParts(usage.outputTokens.today),
    },
    {
      key: "cacheHitRate",
      name: "平均缓存命中率",
      accent: "var(--c-device)",
      total: rateParts(usage.cacheHitRate.total),
      today: rateParts(usage.cacheHitRate.today),
    },
  ]
})

const costFxDivisor = computed(() => (currency.value === "USD" ? fx.value : 1))

const aiSeries = computed(() =>
  aiTokenChart.value.byModel.map((row) => ({
    name: row.name,
    tokens: row.tokens,
    cost: row.cost.map((value) => value / costFxDivisor.value),
  })),
)

const aiCostByDay = computed(() => {
  const rows = aiSeries.value
  const length = aiTokenChart.value.labels.length
  return Array.from({ length }, (_, index) =>
    rows.reduce((sum, row) => sum + (row.cost[index] ?? 0), 0),
  )
})

useMidnightRefresh(refreshData)
</script>

<template>
  <div class="doc-page doc-page--fixed wb-shell dashboard-workbench">
    <WorkbenchHeader
      :title="PAGE_HEADER.title"
      :icon="PAGE_HEADER.icon"
      :icon-gradient="PAGE_HEADER.iconGradient"
    />

    <ErrorState v-if="error" :message="error" @retry="loadData" />

    <div class="doc-body">
      <div class="board">
        <div class="board__stats">
          <StatsAppCard
            label="在线设备"
            :value="stats.devices.online"
            color="sage"
            path="/devices"
            :loading="loading"
          />
          <StatsAppCard
            label="平台助手"
            :value="stats.assistants.total"
            color="gray"
            path="/ai-assistant"
            :loading="loading"
          />
          <StatsAppCard
            label="平台工作流"
            :value="stats.workflows.total"
            color="gray"
            path="/ai-assistant"
            :loading="loading"
          />
          <StatsAppCard
            label="运行中任务"
            :value="stats.runs.active"
            color="rose"
            path="/tasks"
            :loading="loading"
            :live="stats.runs.active > 0"
          />
          <StatsAppCard
            label="模型配置"
            :value="stats.models.total"
            color="ops"
            :path="modelCardPath"
            :loading="loading"
          />
        </div>

        <div class="ledger">
          <section class="ledger__row">
            <div class="ledger__label">
              <OrdinalMark :value="1" label="区块" />
            </div>
            <div class="ledger__body">
              <h3 class="block-title">平台测试用例数量</h3>
              <header class="block-head">
                <div v-if="caseValues.length" class="block-head__nav">
                  <span class="block-head__count">共 {{ stats.cases.total }} 条</span>
                  <span class="pager-txt">第 {{ casesPage + 1 }} / {{ casePages }} 页</span>
                  <button
                    class="pager"
                    type="button"
                    aria-label="上一页"
                    :disabled="casesPage === 0"
                    @click="casesPage -= 1"
                  >
                    ‹
                  </button>
                  <button
                    class="pager"
                    type="button"
                    aria-label="下一页"
                    :disabled="casesPage >= casePages - 1"
                    @click="casesPage += 1"
                  >
                    ›
                  </button>
                </div>
              </header>
              <div class="chart-panel">
                <SkeletonCard v-if="loading" />
                <CategoryBarChart
                  v-else-if="caseValues.length"
                  :labels="caseLabels"
                  :values="caseValues"
                  series-name="用例数量"
                  unit=" 条"
                  @select="openCaseProject"
                />
                <EmptyState
                  v-else
                  text="暂无用例项目"
                  hint="创建用例项目后，这里按项目显示用例数量"
                >
                  <RouterLink to="/cases" class="case-links__cta">前往用例库</RouterLink>
                </EmptyState>
              </div>
              <ul v-if="pagedCases.length" class="case-links">
                <li v-for="card in pagedCases" :key="card.path">
                  <RouterLink :to="card.path">{{ card.name }}</RouterLink>
                </li>
              </ul>
            </div>
          </section>

          <section class="ledger__row">
            <div class="ledger__label">
              <OrdinalMark :value="2" label="区块" />
            </div>
            <div class="ledger__body">
              <div class="block-title-row">
                <h3 class="block-title">AI 用量</h3>
                <button
                  class="mini-btn"
                  type="button"
                  @click="currency = currency === 'CNY' ? 'USD' : 'CNY'"
                >
                  {{ currency === "CNY" ? "人民币" : "美元" }}
                </button>
              </div>
              <div class="ai-cards">
                <template v-if="loading">
                  <SkeletonCard v-for="index in 5" :key="index" />
                </template>
                <template v-else>
                  <div
                    v-for="card in aiCards"
                    :key="card.key"
                    class="tape-card"
                    :style="{ '--tape-accent': card.accent }"
                  >
                    <span class="tape-card__name">{{ card.name }}</span>
                    <span class="tape-card__meta"
                      >累计：<b class="tape-card__number">{{ card.total.num }}</b
                      ><i class="tape-card__unit">{{ card.total.unit }}</i></span
                    >
                    <span class="tape-card__meta"
                      >今日：<b class="tape-card__number">{{ card.today.num }}</b
                      ><i class="tape-card__unit">{{ card.today.unit }}</i></span
                    >
                  </div>
                </template>
              </div>

              <header class="block-head">
                <span class="block-head__title">每日用量与费用</span>
                <span class="block-head__hint"
                  >横轴＝日期（以今天为终点的近 7 天） · 左轴 token · 右轴费用 · 图例＝模型</span
                >
                <div class="block-head__nav">
                  <button class="pager" type="button" aria-label="上一周" disabled>‹</button>
                  <span class="pager-txt">近 7 天</span>
                  <button class="pager" type="button" aria-label="下一周" disabled>›</button>
                </div>
              </header>
              <div class="chart-panel">
                <SkeletonCard v-if="loading" />
                <ModelLineChart
                  v-else-if="aiSeries.length"
                  :labels="aiTokenChart.labels"
                  :series="aiSeries"
                  :unit="moneyUnit()"
                  stack
                  :cost="aiCostByDay"
                />
                <EmptyState v-else text="暂无用量" hint="模型调用产生用量后，这里显示近 7 天分布" />
              </div>
            </div>
          </section>

          <section class="ledger__row">
            <div class="ledger__label">
              <OrdinalMark :value="3" label="区块" />
            </div>
            <div class="ledger__body">
              <h3 class="block-title">助手任务与活动记录</h3>
              <header class="block-head">
                <span class="block-head__title">工作流任务进度</span>
                <span class="block-head__hint"
                  >横轴＝工作流名称 · 纵轴＝任务数量 · 图例＝已完成 / 进行中</span
                >
              </header>
              <div class="chart-panel">
                <SkeletonCard v-if="loading" />
                <WorkflowProgressChart
                  v-else-if="workflowProgress.length"
                  :items="workflowProgress"
                />
                <EmptyState
                  v-else
                  text="暂无工作流任务"
                  hint="工作流任务产生后，这里按工作流显示已完成与进行中的数量"
                />
              </div>
              <ActivityTimeline :items="activities" />
            </div>
          </section>
        </div>
      </div>
    </div>
  </div>
</template>

<style src="./DashboardView.style.css" scoped></style>
