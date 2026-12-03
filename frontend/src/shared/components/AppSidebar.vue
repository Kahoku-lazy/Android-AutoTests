<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from "vue"
import { useRouter, useRoute } from "vue-router"
import { ElMessage, ElMessageBox } from "element-plus"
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

const router = useRouter()
const route = useRoute()

const activeAccount = getUsername()

async function confirmLeaveOnLogout() {
  try {
    await ElMessageBox.confirm(LOGOUT_UNSAVED_MESSAGE, LOGOUT_UNSAVED_TITLE, {
      confirmButtonText: LOGOUT_UNSAVED_CONFIRM,
      cancelButtonText: LOGOUT_UNSAVED_CANCEL,
      type: "warning",
    })
    return true
  } catch {
    return false
  }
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
    <router-link to="/dashboard" class="sidebar__header" :title="collapsed ? '智能化测试平台' : ''">
      <img class="brand-mark" src="/brand/ai-mark.png" alt="" aria-hidden="true" />
      <div v-show="!collapsed" class="sidebar__brand">
        <span class="brand-title"><span class="brand-accent">智能化</span>测试平台</span>
      </div>
    </router-link>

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
              <button
                type="button"
                class="sidebar-menu__item sidebar-menu__item--group"
                :class="{ active: isGroupActive(item) }"
                :style="{ '--mod-color': MOD_COLORS[item.path] || 'var(--c-workflow)' }"
                :aria-expanded="isGroupExpanded(item)"
                :title="collapsed ? item.label : ''"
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

            <router-link
              v-else
              :to="item.path"
              :class="['sidebar-menu__item', { active: isActive(item.path) }]"
              :style="{ '--mod-color': MOD_COLORS[item.path] || 'var(--c-workflow)' }"
              :title="collapsed ? item.label : ''"
            >
              <span class="nav-ico"><i :data-lucide="item.icon" class="nav-lucide-icon"></i></span>
              <span v-show="!collapsed" class="sidebar-menu__label">{{ item.label }}</span>
              <span
                v-if="(item.isDev || item.badge) && !collapsed"
                :class="['sidebar-menu__badge', item.badgeClass || 'sidebar-menu__badge--dev']"
                >{{ item.badge || "开发中" }}</span
              >
            </router-link>
          </template>
        </div>
      </div>
    </nav>

    <div class="sidebar__footer">
      <div class="sidebar__user-card">
        <div class="sidebar__user-display" :title="collapsed ? activeAccount : ''">
          <AnimatedMascot :size="18" />
          <span
            v-show="!collapsed"
            class="sidebar__user-name"
            data-testid="sidebar-active-account"
            >{{ activeAccount }}</span
          >
        </div>
        <div v-show="!collapsed" class="sidebar__user-row">
          <div class="sidebar__user-status">● 在线</div>
          <el-button
            size="small"
            class="logout-btn"
            data-testid="sidebar-logout"
            @click.stop="logout"
          >
            退出
          </el-button>
        </div>
      </div>

      <button
        v-show="collapsed"
        type="button"
        class="sidebar__icon-logout"
        title="退出登录"
        @click.stop="logout"
      >
        ⎋
      </button>

      <button
        type="button"
        class="sidebar__toggle"
        :title="collapsed ? '展开侧边栏' : '收起侧边栏'"
        @click.stop="toggleCollapsed"
      >
        {{ collapsed ? "›" : "‹" }}
      </button>
    </div>

    <div
      v-if="!collapsed"
      class="sidebar__resizer"
      :class="{ 'is-dragging': isResizing }"
      title="拖动调整宽度，双击恢复默认"
      @mousedown="onSidebarResizeStart"
      @dblclick="resetSidebarWidth"
    />
  </aside>
</template>

<style src="./AppSidebar.style.css" scoped></style>
