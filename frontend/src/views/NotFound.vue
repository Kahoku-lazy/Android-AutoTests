<script setup lang="ts">
import { useRouter } from "vue-router"
import DoodleBtn from "@/shared/components/DoodleBtn.vue"

const router = useRouter()

function goHome() {
  router.push("/dashboard")
}

function goBack() {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push("/dashboard")
  }
}
</script>

<template>
  <div class="not-found">
    <div class="not-found__card">
      <div class="not-found__code">404</div>
      <h1 class="not-found__title">页面未找到</h1>
      <p class="not-found__desc">您访问的页面不存在或已被移除</p>
      <div class="not-found__actions">
        <DoodleBtn @click="goHome">返回首页</DoodleBtn>
        <DoodleBtn @click="goBack">返回上一页</DoodleBtn>
      </div>
    </div>
  </div>
</template>

<style scoped>
.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: calc(100% - var(--px-60));
  padding: 40px 20px;
}

.not-found__card {
  text-align: center;
  padding: 60px 40px;
  background: var(--app-bg-card);
  border: var(--size-stroke-sketch) solid var(--ink);
  border-radius: var(--app-radius-lg);
  max-width: var(--px-480);
  width: 100%;
}

.not-found__code {
  font-family: var(--app-font-display);
  font-size: var(--app-size-4xl);
  font-weight: var(--app-font-weight-heavy);
  color: var(--c-dashboard);
  line-height: var(--app-line-height-flat);
  margin-bottom: var(--app-space-md);
}

.not-found__title {
  font-size: var(--app-size-xl);
  font-weight: var(--app-font-weight-bold);
  color: var(--app-text);
  margin: 0 0 var(--app-space-sm);
}

.not-found__desc {
  font-size: var(--app-size-sm);
  color: var(--app-text-secondary);
  margin: 0 0 var(--app-space-xl);
}

.not-found__actions {
  display: flex;
  gap: var(--app-space-sm);
  justify-content: center;
}
</style>
