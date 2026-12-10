<script setup lang="ts">
import type { Money } from '~/types/finance'

const { t } = useLanguage()
const { formatMoney, formatPercent } = useFinanceFormat()

defineProps<{
  balance: Money
  income: Money
  expenses: Money
  netCashFlow: Money
  remainingBudget: Money
  incomeGrowth: number | null
  accountCount: number
}>()
</script>

<template>
  <section class="summary-grid" :aria-label="t('Financial summary')">
    <article class="summary-card balance-card">
      <div class="summary-label">
        <h2>{{ t('Total balance') }}</h2>
        <span>BRL</span>
      </div>
      <p class="summary-value">{{ formatMoney(balance) }}</p>
      <div class="summary-detail">
        <span :class="netCashFlow >= 0 ? 'text-green' : 'text-peach'"
          >{{ netCashFlow >= 0 ? '+' : '−' }} {{ formatMoney(Math.abs(netCashFlow)) }}
          {{ t('in the selected month') }}</span
        ><span>{{
          t(accountCount === 1 ? 'Across {count} account' : 'Across {count} accounts', {
            count: accountCount,
          })
        }}</span>
      </div>
    </article>
    <article class="summary-card">
      <div class="summary-label">
        <h2>{{ t('Income') }}</h2>
        <AppIcon name="arrow" class="text-green" />
      </div>
      <p class="summary-value">{{ formatMoney(income) }}</p>
      <p v-if="incomeGrowth === null" class="summary-detail">{{ t('No income last month') }}</p>
      <p v-else class="summary-detail" :class="incomeGrowth >= 0 ? 'text-green' : 'text-peach'">
        {{ incomeGrowth > 0 ? '+' : '' }}{{ formatPercent(incomeGrowth) }}
        <span>{{ t('vs. last month') }}</span>
      </p>
    </article>
    <article class="summary-card">
      <div class="summary-label">
        <h2>{{ t('Expenses') }}</h2>
        <AppIcon name="arrow" class="text-expense" />
      </div>
      <p class="summary-value text-expense">{{ formatMoney(expenses) }}</p>
      <p class="summary-detail" :class="{ 'text-peach': remainingBudget < 0 }">
        {{ formatMoney(Math.abs(remainingBudget)) }}
        {{ t(remainingBudget >= 0 ? 'left in your budget' : 'over your budget') }}
      </p>
    </article>
  </section>
</template>
