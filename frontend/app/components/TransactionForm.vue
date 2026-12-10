<script setup lang="ts">
import { ref } from 'vue'
import type {
  ExpenseCategory,
  ManagedAccount,
  NewTransaction,
  SavingsGoal,
  TransactionKind,
} from '~/types/finance'

const { t } = useLanguage()

const props = defineProps<{
  pending: boolean
  serverErrors: string[]
  accounts: ManagedAccount[]
  goals: SavingsGoal[]
}>()
const emit = defineEmits<{ save: [transaction: NewTransaction]; cancel: [] }>()
const name = ref('')
const amount = ref<number | string>('')
const kind = ref<TransactionKind>('expense')
const category = ref<ExpenseCategory>('Food & groceries')
const categories: ExpenseCategory[] = ['Housing', 'Food & groceries', 'Lifestyle']
const error = ref('')
const sourceAccountId = ref('')
const destinationAccountId = ref('')
const goalId = ref('')

function submit() {
  if (props.pending) return
  error.value = ''
  const cents = Math.round(Number(amount.value) * 100)
  if (!name.value.trim() || !Number.isSafeInteger(cents) || cents <= 0 || cents > 100000000) {
    error.value = 'Enter a name and an amount between R$ 0.01 and R$ 1,000,000.'
    return
  }
  const details = { name: name.value.trim(), amount: cents, goalId: goalId.value || undefined }
  if (kind.value === 'transfer') {
    if (
      !sourceAccountId.value ||
      !destinationAccountId.value ||
      sourceAccountId.value === destinationAccountId.value
    ) {
      error.value = 'Choose two different accounts for the transfer.'
      return
    }
    emit('save', {
      ...details,
      kind: 'transfer',
      sourceAccountId: sourceAccountId.value,
      destinationAccountId: destinationAccountId.value,
    })
  } else if (kind.value === 'income') {
    emit('save', { ...details, kind: 'income', category: 'Income' })
  } else {
    emit('save', { ...details, kind: 'expense', category: category.value })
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
        }}<select v-model="kind">
          <option value="expense">{{ t('Expense') }}</option>
          <option value="income">{{ t('Income') }}</option>
          <option value="transfer" :disabled="accounts.length < 2">{{ t('Transfer') }}</option>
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
    <label v-if="kind === 'expense'"
      >{{ t('Category')
      }}<select v-model="category">
        <option v-for="option in categories" :key="option" :value="option">{{ t(option) }}</option>
      </select></label
    >
    <div v-if="kind === 'transfer'" class="form-columns">
      <label>
        {{ t('Source account') }}
        <select v-model="sourceAccountId" required>
          <option value="" disabled>{{ t('Choose an account') }}</option>
          <option
            v-for="account in accounts"
            :key="account.id"
            :value="account.id"
            :disabled="account.id === destinationAccountId"
          >
            {{ account.name }}
          </option>
        </select>
      </label>
      <label>
        {{ t('Destination account') }}
        <select v-model="destinationAccountId" required>
          <option value="" disabled>{{ t('Choose an account') }}</option>
          <option
            v-for="account in accounts"
            :key="account.id"
            :value="account.id"
            :disabled="account.id === sourceAccountId"
          >
            {{ account.name }}
          </option>
        </select>
      </label>
    </div>
    <label>
      {{ t('Savings goal (optional)') }}
      <select v-model="goalId" :disabled="pending || goals.length === 0">
        <option value="">{{ t(goals.length ? 'No savings goal' : 'No savings goals yet') }}</option>
        <option v-for="goal in goals" :key="goal.id" :value="goal.id">{{ goal.name }}</option>
      </select>
    </label>
    <p v-if="kind !== 'transfer'" class="form-note">
      {{ t('This transaction will be dated today and added to your default account.') }}
    </p>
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
