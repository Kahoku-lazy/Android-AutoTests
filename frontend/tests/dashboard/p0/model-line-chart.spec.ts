import { describe, expect, it, vi } from "vitest"
import { ref, shallowRef } from "vue"
import { mount } from "@vue/test-utils"
import ModelLineChart from "@/modules/dashboard/components/ModelLineChart.vue"

vi.mock("@/shared/composables/useECharts", () => ({
  useECharts: () => ({ container: ref(null), chart: shallowRef(null) }),
}))

function mountChart() {
  return mount(ModelLineChart, {
    props: {
      labels: ["11/26", "11/27"],
      series: [{ name: "deepseek-chat", tokens: [1200, 800], cost: [1.2, 0.8] }],
      cost: [1.3, 1.0],
      unit: "元",
      stack: true,
    },
  })
}

describe("[P0] 模型用量图可访问性", () => {
  it("容器带可访问名称，概括数据范围与费用合计", () => {
    const label = mountChart().attributes("aria-label")

    expect(label).toContain("近 7 天每日用量与费用")
    expect(label).toContain("deepseek-chat")
    expect(label).toContain("2.0K")
    expect(label).toContain("元")
  })

  it("容器声明为图像角色", () => {
    expect(mountChart().attributes("role")).toBe("img")
  })
})
