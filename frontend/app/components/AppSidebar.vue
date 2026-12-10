<script setup lang="ts">
import type { IconName } from './AppIcon.vue'

const { t } = useLanguage()

defineProps<{ mobileOpen: boolean; activeSection: string; displayName: string; initials: string }>()
const emit = defineEmits<{ navigate: [section: string]; close: []; settings: [] }>()

const navigation: { label: string; icon: IconName; section: string }[] = [
  { label: 'Overview', icon: 'overview', section: 'overview' },
  { label: 'Transactions', icon: 'transactions', section: 'transactions' },
  { label: 'Accounts', icon: 'accounts', section: 'accounts' },
  { label: 'Budgets', icon: 'budgets', section: 'budgets' },
  { label: 'Goals', icon: 'goals', section: 'goals' },
  { label: 'Reports', icon: 'reports', section: 'reports' },
]
</script>

<template>
  <aside
    id="sidebar"
    class="sidebar"
    :class="{ 'is-open': mobileOpen }"
    :aria-label="t('Workspace navigation')"
    @keydown.esc="emit('close')"
  >
    <button
      type="button"
      class="brand"
      :aria-label="t('Orbit overview')"
      @click="emit('navigate', 'overview')"
    >
      <svg width="32" height="32" viewBox="0 0 40 40" aria-hidden="true">
        <g transform="translate(20 20) rotate(-35)">
          <ellipse rx="16" ry="8" fill="none" stroke="currentColor" stroke-width="2" />
          <circle r="5" fill="currentColor" />
        </g>
      </svg>
      <span>orbit</span>
    </button>
    <div class="workspace-label">
      <strong>{{ t('Personal workspace') }}</strong
      ><span>{{ t('Your money, in focus.') }}</span>
    </div>
    <nav :aria-label="t('Main navigation')">
      <button
        v-for="item in navigation"
        :key="item.section"
        type="button"
        class="nav-item"
        :class="{ active: activeSection === item.section }"
        :aria-pressed="activeSection === item.section"
        @click="emit('navigate', item.section)"
      >
        <AppIcon :name="item.icon" :size="22" /><span>{{ t(item.label) }}</span>
      </button>
    </nav>
    <div class="sidebar-bottom">
      <div class="daily-card">
        <strong>{{ t('A little clarity, daily.') }}</strong>
        <p>{{ t('Build a healthier') }}<br />{{ t('relationship with money.') }}</p>
        <button class="text-button" @click="emit('navigate', 'reports')">
          {{ t('Monthly report') }} <AppIcon name="arrow" :size="18" />
        </button>
      </div>
      <button class="settings-link" @click="emit('settings')">{{ t('Settings') }}</button>
      <div class="profile">
        <span class="avatar" aria-hidden="true">{{ initials }}</span>
        <div>
          <strong>{{ displayName }}</strong
          ><span>{{ t('Personal account') }}</span>
        </div>
      </div>
    </div>
  </aside>
</template>
