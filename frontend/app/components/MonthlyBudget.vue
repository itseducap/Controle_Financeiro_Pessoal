<script setup lang="ts">
import { percentage, progressWidth } from '~/utils/format'
import type { BudgetCategory, Money } from '~/types/finance'
import { computed } from 'vue'
import { useChartTooltip } from '~/composables/useChartTooltip'

const { t } = useLanguage()
const { formatMoney, formatNumber } = useFinanceFormat()

const props = defineProps<{ categories: BudgetCategory[]; spent: Money; limit: Money }>()
const emit = defineEmits<{ manage: [] }>()
const { tooltipId, activeKey, anchor, triggerBindings, keepOpen, scheduleClose } = useChartTooltip()
const activeCategory = computed(() =>
  props.categories.find(
    (category) =>
      activeKey.value === `segment-${category.name}` ||
      activeKey.value === `progress-${category.name}`,
  ),
)
const tooltipRows = computed(() =>
  activeCategory.value
    ? [
        {
          label: t('Spent'),
          value: formatMoney(activeCategory.value.spent),
          tone: activeCategory.value.tone,
        },
        { label: t('Budget limit'), value: formatMoney(activeCategory.value.limit) },
        {
          label: t('Used'),
          value: `${percentage(activeCategory.value.spent, activeCategory.value.limit)}%`,
        },
      ]
    : [],
)
</script>

<template>
  <DashboardPanel
    id="budgets"
    :title="t('Monthly budget')"
    heading-id="budget-heading"
    class="budget-panel"
  >
    <template #action
      ><button class="text-button" @click="emit('manage')">{{ t('Manage') }}</button></template
    >
    <p class="budget-total">
      {{ formatMoney(spent, false) }} <span>/ {{ formatNumber(limit) }}</span>
    </p>
    <div
      class="budget-stack"
      role="group"
      :aria-label="t('{percent}% of total budget used', { percent: percentage(spent, limit) })"
    >
      <button
        v-for="category in categories"
        :key="category.name"
        v-bind="triggerBindings(`segment-${category.name}`)"
        type="button"
        class="budget-segment-target"
        :class="{ 'is-active': activeKey === `segment-${category.name}` }"
        :aria-label="
          t('{category}: {amount} spent', {
            category: t(category.name),
            amount: formatMoney(category.spent),
          })
        "
        :style="{ width: `${(category.spent / Math.max(limit, spent, 1)) * 100}%` }"
      >
        <span class="budget-segment" :class="`tone-${category.tone}`" />
      </button>
    </div>
    <div class="budget-categories">
      <div v-for="category in categories" :key="category.name" class="budget-category">
        <div class="budget-category-label">
          <span><i class="dot" :class="`tone-${category.tone}`" />{{ t(category.name) }}</span
          ><span
            >{{ formatMoney(category.spent, false) }} / {{ formatNumber(category.limit) }}</span
          >
        </div>
        <div
          v-bind="triggerBindings(`progress-${category.name}`)"
          class="budget-progress-target"
          :class="{ 'is-active': activeKey === `progress-${category.name}` }"
          tabindex="0"
          role="progressbar"
          :aria-label="t(category.name)"
          :aria-valuenow="Math.min(100, percentage(category.spent, category.limit))"
          :aria-valuetext="
            t('{percent}% of budget used', { percent: percentage(category.spent, category.limit) })
          "
          :aria-valuemin="0"
          :aria-valuemax="100"
        >
          <span class="progress-track"
            ><span
              :class="`tone-${category.tone}`"
              :style="{ width: progressWidth(category.spent, category.limit) }"
          /></span>
        </div>
      </div>
    </div>
    <ChartTooltip
      v-if="activeCategory && anchor"
      :id="tooltipId"
      :anchor="anchor"
      :title="t(activeCategory.name)"
      :subtitle="t('Monthly budget')"
      :rows="tooltipRows"
      @keep-open="keepOpen"
      @leave="scheduleClose"
    />
  </DashboardPanel>
</template>
