<script setup lang="ts">
import { percentage, progressWidth } from '~/utils/format'
import type { SavingsGoal } from '~/types/finance'

const { t } = useLanguage()
const { formatMoney } = useFinanceFormat()

defineProps<{ goals: SavingsGoal[] }>()
const emit = defineEmits<{ create: [] }>()
</script>

<template>
  <DashboardPanel
    id="goals"
    :title="t('Savings goals')"
    heading-id="goals-heading"
    class="goals-panel"
  >
    <template #action
      ><button class="text-button" @click="emit('create')">{{ t('+ New goal') }}</button></template
    >
    <p v-if="!goals.length" class="empty-state">
      {{ t('Create a goal to start tracking your savings.') }}
    </p>
    <TransitionGroup tag="div" name="result" class="goals-list">
      <article v-for="goal in goals" :key="goal.id" class="goal">
        <div class="goal-heading">
          <span class="goal-icon" :class="`text-${goal.tone}`"
            ><AppIcon name="goals" :size="22"
          /></span>
          <div>
            <h3>{{ goal.name }}</h3>
            <p>{{ t('Savings account: {name}', { name: goal.accountName }) }}</p>
            <p v-if="goal.description">{{ goal.description }}</p>
          </div>
        </div>
        <div class="goal-amount">
          <span>{{ formatMoney(goal.saved) }} / {{ formatMoney(goal.target) }}</span
          ><span :class="`text-${goal.tone}`">{{ percentage(goal.saved, goal.target) }}%</span>
        </div>
        <div
          class="progress-track"
          role="progressbar"
          :aria-label="goal.name"
          :aria-valuenow="Math.max(0, Math.min(100, percentage(goal.saved, goal.target)))"
          :aria-valuetext="t('{percent}% saved', { percent: percentage(goal.saved, goal.target) })"
          :aria-valuemin="0"
          :aria-valuemax="100"
        >
          <span
            :class="`tone-${goal.tone}`"
            :style="{ width: progressWidth(goal.saved, goal.target) }"
          />
        </div>
      </article>
    </TransitionGroup>
  </DashboardPanel>
</template>
