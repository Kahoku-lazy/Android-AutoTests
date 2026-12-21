<script setup lang="ts">
import LoginErrorOverlay from "@/views/components/LoginErrorOverlay.vue"
import RegisterCard from "@/views/components/RegisterCard.vue"
import { useSetupView } from "./SetupView.logic"

const {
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
} = useSetupView()
</script>

<template>
  <div class="login-page" data-testid="setup-page">
    <div class="login-page__doodles" aria-hidden="true">
      <svg
        class="login-doodle login-doodle--swirl"
        width="32"
        height="32"
        viewBox="0 0 32 32"
        fill="none"
      >
        <path
          d="M16 16 Q16 10 22 10 Q28 10 28 16 Q28 24 20 24 Q10 24 10 14 Q10 6 20 6 Q30 6 30 16"
          stroke="var(--ink)"
          stroke-width="2"
          stroke-linecap="round"
          opacity="0.28"
        />
      </svg>
      <svg
        class="login-doodle login-doodle--ring"
        width="56"
        height="56"
        viewBox="0 0 60 60"
        fill="none"
      >
        <circle
          cx="30"
          cy="30"
          r="28"
          stroke="var(--comp-paper-mark-brown)"
          stroke-width="6"
          fill="none"
          opacity="0.12"
        />
        <circle
          cx="30"
          cy="30"
          r="22"
          stroke="var(--comp-paper-mark-brown)"
          stroke-width="1.5"
          fill="none"
          opacity="0.12"
        />
      </svg>
      <svg
        class="login-doodle login-doodle--star-a"
        width="14"
        height="14"
        viewBox="0 0 24 24"
        fill="none"
      >
        <path
          d="M12 2 L13.5 9 L20 9 L14.5 13.5 L16.5 20.5 L12 16.5 L7.5 20.5 L9.5 13.5 L4 9 L10.5 9 Z"
          fill="var(--comp-paper-mark-yellow)"
          stroke="var(--comp-paper-mark-yellow)"
          stroke-width="1"
          stroke-linejoin="round"
        />
      </svg>
      <svg
        class="login-doodle login-doodle--star-b"
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
      >
        <path
          d="M12 2 L13.5 9 L20 9 L14.5 13.5 L16.5 20.5 L12 16.5 L7.5 20.5 L9.5 13.5 L4 9 L10.5 9 Z"
          fill="var(--comp-paper-mark-red)"
          stroke="var(--comp-paper-mark-red)"
          stroke-width="1"
          stroke-linejoin="round"
        />
      </svg>
    </div>

    <div class="hero">
      <div class="hero__intro">
        <header class="hero__header">
          <div class="hero__title-row">
            <h1 class="hero-title">AI 智能化测试平台</h1>
            <span class="hero__version">首次初始化</span>
          </div>
          <p class="hero__tagline">当前平台还没有超级管理员</p>
          <p class="hero__tagline">请先创建首个超级管理员账号</p>
          <p class="hero__tagline">完成后将自动登录并进入工作台</p>
        </header>
      </div>

      <div class="hero-sketch">
        <div class="meeting-doodle" data-testid="setup-doodle">
          <div class="meeting-doodle__tape" aria-hidden="true"></div>
          <h2 class="meeting-doodle__title" data-testid="setup-title">首次初始化</h2>
          <div class="meeting-doodle__lines" aria-hidden="true">
            <span class="doodle-line"></span>
            <span class="doodle-line doodle-line--teal"></span>
            <span class="doodle-line doodle-line--short"></span>
            <span class="doodle-line doodle-line--red"></span>
          </div>

          <div class="meeting-doodle__body">
            <LoginErrorOverlay
              :visible="!!serverError"
              :message="serverError"
              @close="clearServerError"
            />

            <RegisterCard
              v-model:username="username"
              v-model:email="email"
              v-model:password="password"
              v-model:password2="password2"
              :loading="loading"
              :errors="errors"
              :can-submit="canSubmit"
              submit-text="创建超级管理员并登录 →"
              @submit="handleSubmit"
              @switch-to-login="goLogin"
            />
          </div>
        </div>
      </div>
    </div>

    <footer class="login-footer">
      <span>AI Automated Testing Platform · 首次初始化仅可使用一次</span>
    </footer>
  </div>
</template>

<style src="./LoginView.style.css" scoped></style>
