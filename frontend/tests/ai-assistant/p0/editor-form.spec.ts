import { describe, expect, it } from "vitest"
import {
  blankForm,
  formFromCard,
  toSkillSelection,
  toToolSelection,
} from "@/modules/ai-assistant/helpers/editor-form"
import { markerVars } from "@/modules/ai-assistant/helpers/marker"
import type { AssistantCard } from "@/modules/ai-assistant/types"

const card: AssistantCard = {
  assistant_id: "20261116_K3M",
  display_name: "小助",
  has_avatar: false,
  marker: "moss",
  model_config_id: 1,
  provider: "deepseek",
  api_key_env: "DEEPSEEK_API_KEY",
  model_name: "deepseek-flash",
  base_url: "https://api.deepseek.com",
  api_protocol: "deepseek",
  system_prompt: "你是执行者",
  agent_kind: "executor",
  tools: [{ domain: "adb", preset: "readonly", add: [], remove: ["reboot"] }],
  skills: ["device-management"],
}

describe("助手配置表单数据", () => {
  it("空白表单不挂工具", () => {
    const form = blankForm()
    expect(toToolSelection(form)).toEqual([])
    expect(toSkillSelection(form)).toEqual([])
  })

  it("由名片回填工具域与预设", () => {
    const form = formFromCard(card)
    expect(form.displayName).toBe("小助")
    expect(form.modelConfigId).toBe(1)
    expect(form.systemPrompt).toBe("你是执行者")
    expect(form.agentKind).toBe("executor")
    expect(toToolSelection(form)).toEqual([
      { domain: "adb", preset: "readonly", add: [], remove: ["reboot"] },
    ])
    expect(toSkillSelection(form)).toEqual(["device-management"])
  })

  it("技能名单去重后保存", () => {
    const form = blankForm()
    form.skills = ["device-management", "device-management"]
    expect(toSkillSelection(form)).toEqual(["device-management"])
  })

  it("笔色映射到模块令牌，未知键回落 teal", () => {
    expect(markerVars("moss")).toEqual({ "--assistant-marker": "var(--assistant-marker-moss)" })
    expect(markerVars("unknown")).toEqual({ "--assistant-marker": "var(--assistant-marker-teal)" })
  })
})
