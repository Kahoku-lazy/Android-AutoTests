<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from "vue"
import { useRouter, useRoute } from "vue-router"
import { ElMessage } from "element-plus"
import { confirmDecision } from "@/shared/components/patterns/confirm"
import { animate } from "animejs"
import { sidebarNavEnter } from "../animations"
import { NAV_CATEGORIES, MOD_COLORS } from "./sidebarNavConfig"
import { useSidebarResize } from "../composables/useSidebarResize"
import { useAuthUser } from "../composables/useAuthUser"
import { hasUnsavedChanges } from "../composables/useUnsavedChanges"
import { clearSession, getUsername } from "@/shared/auth/token-storage"
import { logout as logoutApi } from "@/shared/api/auth"
import {
  LOGOUT_UNSAVED_CANCEL,
  LOGOUT_UNSAVED_CONFIRM,
  LOGOUT_UNSAVED_MESSAGE,
  LOGOUT_UNSAVED_TITLE,
  runLogout,
} from "@/shared/helpers/logout"
import AnimatedMascot from "./AnimatedMascot.vue"
import AppTooltip from "./AppTooltip.vue"

const router = useRouter()
const route = useRoute()

const activeAccount = getUsername()

async function confirmLeaveOnLogout() {
  return confirmDecision({
    title: LOGOUT_UNSAVED_TITLE,
    message: LOGOUT_UNSAVED_MESSAGE,
    severity: "danger",
    confirmText: LOGOUT_UNSAVED_CONFIRM,
    cancelText: LOGOUT_UNSAVED_CANCEL,
  })
}

async function logout() {
  await runLogout({
    hasUnsaved: hasUnsavedChanges,
    confirmDiscard: confirmLeaveOnLogout,
    revoke: () => logoutApi(),
    clearSession,
    goToLogin: () => {
      void router.push("/login")
    },
    onRevokeError: (error) => {
      const data = error?.response?.data

      if (error?.response?.status === 503 && data?.retry) {
        ElMessage.warning(data.message || "服务暂时异常，请稍后重试")
      }
    },
  })
}

const {
  sidebarWidth,
  isResizing,
  collapsed,
  applySidebarWidth,
  toggleCollapsed,
  onSidebarResizeStart,
  onSidebarResizeMove,
  onSidebarResizeEnd,
  resetSidebarWidth,
  initSidebarWidth,
} = useSidebarResize()

const { isOperator } = useAuthUser()
const categories = computed(() =>
  NAV_CATEGORIES.filter((cat) => !cat.requiresOperator || isOperator.value),
)

const expandedGroups = ref(new Set())

function isActive(path) {
  return route.path === path || route.path.startsWith(path + "/")
}

function isGroupActive(item) {
  return !!item.children?.some((sub) => isActive(sub.path))
}

function isGroupExpanded(item) {
  return expandedGroups.value.has(item.path)
}

function toggleGroup(item) {
  const next = new Set(expandedGroups.value)
  if (next.has(item.path)) {
    next.delete(item.path)
  } else {
    next.add(item.path)
  }
  expandedGroups.value = next
}

function onGroupClick(item) {
  if (collapsed.value) {
    router.push(item.children[0].path)
    return
  }
  toggleGroup(item)

  nextTick(() => {
    if (window.lucide) window.lucide.createIcons()
  })
}

watch(
  () => route.path,
  () => {
    for (const cat of categories.value) {
      for (const item of cat.items) {
        if (item.children?.some((sub) => isActive(sub.path))) {
          const next = new Set(expandedGroups.value)
          if (!next.has(item.path)) {
            next.add(item.path)
            expandedGroups.value = next
          }
        }
      }
    }
  },
  { immediate: true },
)

onMounted(async () => {
  initSidebarWidth()
  window.addEventListener("mousemove", onSidebarResizeMove)
  window.addEventListener("mouseup", onSidebarResizeEnd)
  await nextTick()

  if (window.lucide) window.lucide.createIcons()
  sidebarNavEnter(".sidebar-menu__item")

  animate(".sidebar__brand", {
    opacity: [0, 1],
    duration: 400,
    ease: "outCubic",
  })
})

onUnmounted(() => {
  window.removeEventListener("mousemove", onSidebarResizeMove)
  window.removeEventListener("mouseup", onSidebarResizeEnd)
  document.body.style.cursor = ""
  document.body.style.userSelect = ""
})
</script>

<template>
  <aside
    class="sidebar"
    data-testid="app-sidebar"
    :class="{ 'sidebar--resizing': isResizing, 'sidebar--collapsed': collapsed }"
  >
    <!-- 头部品牌（高度与主区 wb-header 底边对齐） -->
    <AppTooltip content="智能化测试平台" :disabled="!collapsed">
      <router-link to="/dashboard" class="sidebar__header">
        <span v-show="collapsed" class="brand-title brand-title--compact">
          <span class="brand-accent">智</span>
        </span>
        <div v-show="!collapsed" class="sidebar__brand">
          <span class="brand-title"><span class="brand-accent">智能化</span>测试平台</span>
        </div>
      </router-link>
    </AppTooltip>

    <nav class="sidebar__nav">
      <div v-for="cat in categories" :key="cat.key" class="sidebar__group">
        <div
          v-if="cat.label && !collapsed"
          :class="['sidebar__group-label', `sidebar__group-label--${cat.key}`]"
        >
          {{ cat.label }}
        </div>
        <div class="nav-section-items">
          <template v-for="item in cat.items" :key="item.path">
            <template v-if="item.children">
              <AppTooltip :content="item.label" :disabled="!collapsed">
                <button
                  type="button"
                  class="sidebar-menu__item sidebar-menu__item--group"
                  :class="{ active: isGroupActive(item) }"
                  :style="{ '--mod-color': MOD_COLORS[item.path] || 'var(--c-workflow)' }"
                  :aria-expanded="isGroupExpanded(item)"
                  @click="onGroupClick(item)"
                >
                  <span class="nav-ico"
                    ><i :data-lucide="item.icon" class="nav-lucide-icon"></i
                  ></span>
                  <span v-show="!collapsed" class="sidebar-menu__label">{{ item.label }}</span>
                  <span
                    v-show="!collapsed"
                    class="sidebar-menu__chevron"
                    :class="{ open: isGroupExpanded(item) }"
                    >▾</span
                  >
                </button>
              </AppTooltip>
              <div v-show="isGroupExpanded(item) && !collapsed" class="sidebar-menu__sub">
                <router-link
                  v-for="sub in item.children"
                  :key="sub.path"
                  :to="sub.path"
                  :class="[
                    'sidebar-menu__item',
                    'sidebar-menu__item--sub',
                    { active: isActive(sub.path) },
                  ]"
                  :style="{
                    '--mod-color':
                      MOD_COLORS[sub.path] || MOD_COLORS[item.path] || 'var(--c-workflow)',
                  }"
                >
                  <span class="nav-ico nav-ico--sub"
                    ><i :data-lucide="sub.icon" class="nav-lucide-icon nav-lucide-icon--sub"></i
                  ></span>
                  <span class="sidebar-menu__label">{{ sub.label }}</span>
                </router-link>
              </div>
            </template>

            <AppTooltip v-else :content="item.label" :disabled="!collapsed">
              <router-link
                :to="item.path"
                :class="['sidebar-menu__item', { active: isActive(item.path) }]"
                :style="{ '--mod-color': MOD_COLORS[item.path] || 'var(--c-workflow)' }"
              >
                <span class="nav-ico"
                  ><i :data-lucide="item.icon" class="nav-lucide-icon"></i
                ></span>
                <span v-show="!collapsed" class="sidebar-menu__label">{{ item.label }}</span>
                <span
                  v-if="(item.isDev || item.badge) && !collapsed"
                  :class="['sidebar-menu__badge', item.badgeClass || 'sidebar-menu__badge--dev']"
                  >{{ item.badge || "开发中" }}</span
                >
              </router-link>
            </AppTooltip>
          </template>
        </div>
      </div>
    </nav>

    <div class="sidebar__footer">
      <div class="sidebar__user-card">
        <AppTooltip :content="activeAccount" :disabled="!collapsed">
          <div class="sidebar__user-display">
            <AnimatedMascot :size="18" />
            <span
              v-show="!collapsed"
              class="sidebar__user-name"
              data-testid="sidebar-active-account"
              >{{ activeAccount }}</span
            >
          </div>
        </AppTooltip>
        <div v-show="!collapsed" class="sidebar__user-row">
          <div class="sidebar__user-status">● 在线</div>
          <button
            type="button"
            class="control-key control-key--danger"
            data-testid="sidebar-logout"
            @click.stop="logout"
          >
            退出
          </button>
        </div>
      </div>

      <AppTooltip content="退出登录">
        <button
          v-show="collapsed"
          type="button"
          class="sidebar__icon-logout"
          aria-label="退出登录"
          @click.stop="logout"
        >
          ⎋
        </button>
      </AppTooltip>

      <AppTooltip :content="collapsed ? '展开侧边栏' : '收起侧边栏'">
        <button type="button" class="sidebar__toggle" @click.stop="toggleCollapsed">
          {{ collapsed ? "›" : "‹" }}
        </button>
      </AppTooltip>
    </div>

    <AppTooltip v-if="!collapsed" content="拖动调整宽度，双击恢复默认">
      <div
        class="sidebar__resizer"
        :class="{ 'is-dragging': isResizing }"
        @mousedown="onSidebarResizeStart"
        @dblclick="resetSidebarWidth"
      />
    </AppTooltip>
  </aside>
</template>

<style src="./AppSidebar.style.css" scoped></style>
