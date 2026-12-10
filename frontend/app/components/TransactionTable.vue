<script setup lang="ts">
import type { Transaction } from '~/types/finance'

const { t } = useLanguage()
const { formatDate, formatMoney } = useFinanceFormat()

defineProps<{
  transactions: Transaction[]
  expanded: boolean
  searching: boolean
  loading: boolean
  error: string
  hasMore: boolean
  dedicated?: boolean
}>()
const emit = defineEmits<{ toggleAll: []; loadMore: [] }>()
</script>

<template>
  <DashboardPanel
    id="transactions"
    :title="t(dedicated ? 'All transactions' : 'Recent transactions')"
    heading-id="transactions-heading"
    class="transactions-panel"
  >
    <template #action
      ><button
        v-if="!dedicated"
        class="text-button"
        :disabled="searching"
        @click="emit('toggleAll')"
      >
        {{ t(expanded ? 'Show less' : 'View all') }}
      </button></template
    >
    <div class="table-scroll">
      <table>
        <caption class="sr-only">
          {{
            t(
              searching ? 'Search results' : dedicated ? 'All transactions' : 'Recent transactions',
            )
          }},
          {{
            t('all amounts in BRL')
          }}
        </caption>
        <thead>
          <tr>
            <th scope="col">{{ t('Transaction') }}</th>
            <th scope="col">{{ t('Category') }}</th>
            <th scope="col">{{ t('Date') }}</th>
            <th scope="col">{{ t('Amount') }}</th>
          </tr>
        </thead>
        <TransitionGroup tag="tbody" name="table-result">
          <tr v-for="transaction in transactions" :key="transaction.id">
            <td>
              <div class="transaction-name">
                <span
                  class="transaction-avatar"
                  :class="
                    transaction.kind === 'income'
                      ? 'text-green'
                      : transaction.kind === 'expense'
                        ? 'text-expense'
                        : 'text-purple'
                  "
                  >{{ transaction.name.charAt(0) }}</span
                >
                <div>
                  <span>{{ transaction.name }}</span>
                  <small v-if="transaction.goal" class="transaction-goal">
                    {{ t('Savings goal: {name}', { name: transaction.goal.name }) }}
                  </small>
                </div>
              </div>
            </td>
            <td>{{ t(transaction.category) }}</td>
            <td>
              <time :datetime="transaction.date">{{ formatDate(transaction.date) }}</time>
            </td>
            <td
              class="transaction-amount"
              :class="{
                'text-green': transaction.kind === 'income',
                'text-expense': transaction.kind === 'expense',
              }"
            >
              {{ transaction.kind === 'income' ? '+' : transaction.kind === 'expense' ? '−' : '' }}
              {{ formatMoney(transaction.amount) }}
            </td>
          </tr>
        </TransitionGroup>
      </table>
    </div>
    <p v-if="loading" class="empty-state" role="status">{{ t('Loading transactions…') }}</p>
    <div v-else-if="error" class="dashboard-notice" role="alert">
      <span>{{ t(error) }}</span>
      <button type="button" class="text-button" @click="emit('loadMore')">
        {{ t('Try again') }}
      </button>
    </div>
    <p v-else-if="!transactions.length" class="empty-state" role="status">
      {{
        t(
          searching
            ? 'No transactions found. Try another name or category.'
            : 'No transactions yet.',
        )
      }}
    </p>
    <button
      v-else-if="hasMore"
      type="button"
      class="text-button transaction-more"
      @click="emit('loadMore')"
    >
      {{ t('Load more') }}
    </button>
  </DashboardPanel>
</template>

<style scoped>
.transaction-goal {
  display: block;
  margin-block-start: 2px;
  color: var(--color-muted);
}
</style>
