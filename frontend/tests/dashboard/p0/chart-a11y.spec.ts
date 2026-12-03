import { describe, expect, it, vi } from "vitest"
import { ref, shallowRef } from "vue"
import { mount } from "@vue/test-utils"
import CategoryBarChart from "@/modules/dashboard/components/CategoryBarChart.vue"
import WorkflowProgressChart from "@/modules/dashboard/components/WorkflowProgressChart.vue"

vi.mock("@/shared/composables/useECharts", () => ({
  useECharts: () => ({ container: ref(null), chart: shallowRef(null) }),
}))

describe("[P0] 图表可访问性", () => {
  it("用例库柱状图容器声明为图像并概括每根柱的数值", () => {
    const wrapper = mount(CategoryBarChart, {
      props: {
        labels: ["H6810", "网关联调"],
        values: [186, 143],
        seriesName: "用例数量",
        unit: " 条",
      },
    })
    const label = wrapper.attributes("aria-label")

    expect(wrapper.attributes("role")).toBe("img")
    expect(label).toContain("用例数量柱状图")
    expect(label).toContain("H6810 186 条")
    expect(label).toContain("网关联调 143 条")
  })

  it("工作流进度图容器声明为图像并概括完成/进行中数量", () => {
    const wrapper = mount(WorkflowProgressChart, {
      props: {
        items: [{ name: "UI执行", done: 42, running: 5 }],
      },
    })
    const label = wrapper.attributes("aria-label")

    expect(wrapper.attributes("role")).toBe("img")
    expect(label).toContain("工作流任务进度")
    expect(label).toContain("UI执行 已完成 42，进行中 5")
  })
})
