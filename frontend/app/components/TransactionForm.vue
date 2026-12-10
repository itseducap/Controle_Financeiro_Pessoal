<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { financeToday } from '~/utils/format'
import type {
  ExpenseCategory,
  ManagedAccount,
  NewTransaction,
  SavingsGoal,
  TransactionKind,
} from '~/types/finance'

const { t } = useLanguage()
const { formatMoney } = useFinanceFormat()

const props = defineProps<{
  pending: boolean
  serverErrors: string[]
  accounts: ManagedAccount[]
  goals: SavingsGoal[]
  referenceMonth: string
}>()
const emit = defineEmits<{ save: [transaction: NewTransaction]; cancel: [] }>()
const name = ref('')
const amount = ref<number | string>('')
const today = financeToday()
const date = ref(props.referenceMonth === today.slice(0, 7) ? today : `${props.referenceMonth}-01`)
const kind = ref<TransactionKind>('expense')
const category = ref<ExpenseCategory>('Food & groceries')
const categories: ExpenseCategory[] = ['Housing', 'Food & groceries', 'Lifestyle']
const error = ref('')
const accountId = ref('')
const sourceAccountId = ref('')
const destinationAccountId = ref('')
const goalId = ref('')
const cashAccounts = computed(() =>
  props.accounts.filter((account) => account.type !== 'credit-card'),
)
const cards = computed(() => props.accounts.filter((account) => account.type === 'credit-card'))
const isPayment = computed(() => kind.value === 'bill-payment')
const needsTwoAccounts = computed(() => kind.value === 'transfer' || isPayment.value)
const eligibleAccounts = computed(() =>
  kind.value === 'income' ? cashAccounts.value : props.accounts,
)
const destinations = computed(() => (isPayment.value ? cards.value : cashAccounts.value))
const paymentCard = computed(() =>
  cards.value.find((card) => card.id === destinationAccountId.value),
)
const eligibleGoals = computed(() => {
  if (
    kind.value !== 'transfer' ||
    !destinationAccountId.value ||
    sourceAccountId.value === destinationAccountId.value
  )
    return []
  return props.goals.filter((goal) => goal.accountId === destinationAccountId.value)
})

watch(eligibleGoals, (goals) => {
  if (!goals.some((goal) => goal.id === goalId.value)) goalId.value = ''
})

watch(
  eligibleAccounts,
  (accounts) => {
    if (!accounts.some((account) => account.id === accountId.value)) {
      accountId.value = (accounts.find((account) => account.isDefault) ?? accounts[0])?.id ?? ''
    }
  },
  { immediate: true },
)
watch(destinations, (accounts) => {
  if (!accounts.some((account) => account.id === destinationAccountId.value)) {
    destinationAccountId.value = ''
  }
})

const kindOptions = computed(
  () =>
    [
      { value: 'expense', label: t('Expense') },
      { value: 'income', label: t('Income'), disabled: !cashAccounts.value.length },
      { value: 'transfer', label: t('Transfer'), disabled: cashAccounts.value.length < 2 },
      {
        value: 'bill-payment',
        label: t('Pay credit card bill'),
        disabled: !cashAccounts.value.length || !cards.value.length,
      },
    ] as const,
)

function accountOptions(accounts: ManagedAccount[], excludedId?: string) {
  return [
    { value: '', label: t('Choose an account'), disabled: true },
    ...accounts.map((account) => ({
      value: account.id,
      label: account.name,
      disabled: account.id === excludedId,
    })),
  ]
}

function submit() {
  if (props.pending) return
  error.value = ''
  const cents = Math.round(Number(amount.value) * 100)
  if (!name.value.trim() || !Number.isSafeInteger(cents) || cents <= 0 || cents > 100000000) {
    error.value = 'Enter a name and an amount between R$ 0.01 and R$ 1,000,000.'
    return
  }
  const details = { name: name.value.trim(), amount: cents, date: date.value }
  if (kind.value === 'transfer' || kind.value === 'bill-payment') {
    if (
      !sourceAccountId.value ||
      !destinationAccountId.value ||
      sourceAccountId.value === destinationAccountId.value
    ) {
      error.value = 'Choose two different accounts for the transfer.'
      return
    }
    const transfer = {
      ...details,
      sourceAccountId: sourceAccountId.value,
      destinationAccountId: destinationAccountId.value,
    }
    if (kind.value === 'bill-payment') emit('save', { ...transfer, kind: 'bill-payment' })
    else {
      const goal = eligibleGoals.value.find((item) => item.id === goalId.value)
      emit('save', { ...transfer, kind: 'transfer', goalId: goal?.id })
    }
  } else if (!accountId.value) {
    error.value = 'Choose one of your active accounts.'
  } else if (kind.value === 'income') {
    emit('save', { ...details, kind: 'income', category: 'Income', accountId: accountId.value })
  } else {
    emit('save', {
      ...details,
      kind: 'expense',
      category: category.value,
      accountId: accountId.value,
    })
  }
}
</script>

<template>
  <form class="demo-form" @submit.prevent="submit">
    <label
      >{{ t('Description')
      }}<input
        v-model="name"
        required
        maxlength="60"
        :placeholder="t('e.g. Coffee with friends')"
        autocomplete="off"
    /></label>
    <div class="form-columns">
      <label
        >{{ t('Type')
        }}<select v-model="kind" :disabled="pending">
          <option
            v-for="option in kindOptions"
            :key="option.value"
            :value="option.value"
            :disabled="'disabled' in option && option.disabled"
          >
            {{ option.label }}
          </option>
        </select></label
      ><label
        >{{ t('Amount (BRL)')
        }}<input
          v-model="amount"
          type="number"
          required
          min="0.01"
          max="1000000"
          step="0.01"
          :placeholder="t('0.00')"
          inputmode="decimal"
      /></label>
    </div>
    <label
      >{{ t('Date')
      }}<input
        v-model="date"
        type="date"
        required
        min="0001-01-01"
        :max="today"
        :disabled="pending"
    /></label>
    <label v-if="kind === 'expense'"
      >{{ t('Category')
      }}<select v-model="category" :disabled="pending">
        <option
          v-for="option in categories.map((value) => ({ value, label: t(value) }))"
          :key="option.value"
          :value="option.value"
          :disabled="'disabled' in option && option.disabled"
        >
          {{ option.label }}
        </option>
      </select></label
    >
    <label v-if="!needsTwoAccounts">
      {{ t('Account') }}
      <select v-model="accountId" required :disabled="pending">
        <option
          v-for="option in accountOptions(eligibleAccounts)"
          :key="option.value"
          :value="option.value"
          :disabled="'disabled' in option && option.disabled"
        >
          {{ option.label }}
        </option>
      </select>
    </label>
    <div v-else class="form-columns">
      <label>
        {{ t('Source account') }}
        <select v-model="sourceAccountId" required :disabled="pending">
          <option
            v-for="option in accountOptions(cashAccounts, destinationAccountId)"
            :key="option.value"
            :value="option.value"
            :disabled="'disabled' in option && option.disabled"
          >
            {{ option.label }}
          </option>
        </select>
      </label>
      <label>
        {{ t(isPayment ? 'Credit card to pay' : 'Destination account') }}
        <select v-model="destinationAccountId" required :disabled="pending">
          <option
            v-for="option in accountOptions(destinations, sourceAccountId)"
            :key="option.value"
            :value="option.value"
            :disabled="'disabled' in option && option.disabled"
          >
            {{ option.label }}
          </option>
        </select>
      </label>
    </div>
    <p v-if="isPayment && paymentCard?.billDue != null" class="form-note">
      {{ t('Outstanding bill: {amount}', { amount: formatMoney(paymentCard.billDue) }) }}
    </p>
    <label v-if="eligibleGoals.length">
      {{ t('Savings goal (optional)') }}
      <select v-model="goalId" :disabled="pending">
        <option value="">{{ t('No savings goal') }}</option>
        <option v-for="goal in eligibleGoals" :key="goal.id" :value="goal.id">
          {{ goal.name }}
        </option>
      </select>
    </label>
    <p v-if="error" class="form-error" role="alert">{{ t(error) }}</p>
    <p v-else-if="serverErrors.length" class="form-error" role="alert">
      {{ serverErrors.map((message) => t(message)).join(' ') }}
    </p>
    <div class="form-actions">
      <button type="button" class="secondary-button" :disabled="pending" @click="emit('cancel')">
        {{ t('Cancel') }}
      </button>
      <button type="submit" class="primary-button" :disabled="pending">
        {{ t(pending ? 'Saving…' : 'Add transaction') }}
      </button>
    </div>
  </form>
</template>
