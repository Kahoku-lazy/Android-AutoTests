import { computed, ref } from "vue"
import { useRouter } from "vue-router"
import { ElMessage } from "element-plus"

import { createFirstSuperuser } from "@/shared/api/auth"
import { saveSession } from "@/shared/auth/token-storage"
import { validateRegisterFields } from "@/shared/composables/useLoginForm"
import { getApiErrorMessage } from "@/shared/types/api-error"

export function useSetupView() {
  const router = useRouter()
  const username = ref("")
  const email = ref("")
  const password = ref("")
  const password2 = ref("")
  const loading = ref(false)
  const serverError = ref("")

  const errors = validateRegisterFields(username, password, password2, email)
  const canSubmit = computed(() => Object.keys(errors.value).length === 0)

  function clearServerError() {
    serverError.value = ""
  }

  function goLogin() {
    router.push("/login")
  }

  async function handleSubmit() {
    if (!canSubmit.value) {
      const firstError =
        errors.value.username ||
        errors.value.email ||
        errors.value.password ||
        errors.value.password2
      ElMessage.warning(firstError || "请完善表单")
      return
    }
    clearServerError()
    loading.value = true
    try {
      const name = username.value.trim()
      const data = await createFirstSuperuser(
        name,
        password.value.trim(),
        password2.value.trim(),
        email.value.trim(),
      )
      if (data.status && data.data && "refresh_token" in data.data) {
        saveSession(name, data.data.access_token, data.data.refresh_token)
        ElMessage.success("初始化完成，正在进入工作台...")
        router.push("/dashboard")
      } else {
        serverError.value = data.message || "初始化失败"
      }
    } catch (e: unknown) {
      serverError.value = getApiErrorMessage(e)
    } finally {
      loading.value = false
    }
  }

  return {
    username,
    email,
    password,
    password2,
    loading,
    serverError,
    errors,
    canSubmit,
    clearServerError,
    handleSubmit,
    goLogin,
  }
}
