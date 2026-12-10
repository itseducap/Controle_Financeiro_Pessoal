<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import {
  accountTypes,
  type AccountType,
  type AccountTypeDetails,
  type ManagedAccount,
  type NewAccount,
} from '~/types/finance'

const { t } = useLanguage()

const props = defineProps<{
  pending: boolean
  serverErrors: string[]
  initialType?: AccountType
  account?: ManagedAccount | null
}>()
const emit = defineEmits<{ save: [account: NewAccount]; cancel: [] }>()
const name = ref(props.account?.name ?? '')
const description = ref(props.account?.description ?? '')
const type = ref<AccountType>(props.account?.type ?? props.initialType ?? 'wallet')
const isCredit = computed(() => type.value === 'credit-card')
const openingBalance = ref<number | string>('')
const error = ref('')
const maxBalance = 100_000_000
const maxLimit = 9_999_999_999.99
const maxYield = 999.99
const values = reactive<Record<keyof AccountTypeDetails, number | string>>({
  limit: props.account?.creditLimit != null ? props.account.creditLimit / 100 : '',
  yieldRate: '',
  statementClosingDay: '',
  statementDueDay: '',
})
const fields = {
  limit: { label: 'Account limit (BRL, optional)', min: 0, max: maxLimit, step: 0.01 },
  yieldRate: { label: 'Yield rate (%, optional)', min: -maxYield, max: maxYield, step: 0.01 },
  statementClosingDay: { label: 'Statement closing day (optional)', min: 1, max: 31, step: 1 },
  statementDueDay: { label: 'Statement payment due day (optional)', min: 1, max: 31, step: 1 },
}
const fieldsByType: Partial<Record<AccountType, (keyof AccountTypeDetails)[]>> = {
  checking: ['limit'],
  savings: ['yieldRate'],
  investment: ['yieldRate'],
  'credit-card': ['limit', 'statementClosingDay', 'statementDueDay'],
}
const visibleFields = computed(() =>
  props.account ? (isCredit.value ? (['limit'] as const) : []) : (fieldsByType[type.value] ?? []),
)

function submit() {
  if (props.pending) return
  error.value = ''
  const cleanName = name.value.trim()
  const cents = Math.round(Number(openingBalance.value) * 100)
  if (!cleanName) {
    error.value = 'Enter an account name.'
    return
  }
  if (!Number.isSafeInteger(cents) || Math.abs(cents) > maxBalance * 100) {
    error.value = 'Enter an opening balance between -R$ 100,000,000 and R$ 100,000,000.'
    return
  }
  const details: AccountTypeDetails = {}
  for (const key of visibleFields.value) {
    if (values[key] === '') continue
    const value = Number(values[key])
    details[key] = fields[key].step === 1 ? value : Math.round(value * 100)
  }
  emit('save', {
    name: cleanName,
    description: description.value.trim(),
    ...(!props.account && !isCredit.value ? { openingBalance: cents } : {}),
    type: type.value,
    ...details,
  })
}
</script>

<template>
  <form class="demo-form" @submit.prevent="submit">
    <label v-if="!account">
      {{ t('Account type') }}
      <select v-model="type" :disabled="pending">
        <option v-for="option in accountTypes" :key="option.value" :value="option.value">
          {{ t(option.label) }}
        </option>
      </select>
    </label>
    <label>
      {{ t('Account name') }}
      <input
        v-model="name"
        required
        maxlength="100"
        :placeholder="t('e.g. Savings')"
        :disabled="pending"
      />
    </label>
    <label>
      {{ t('Description (optional)') }}
      <input v-model="description" maxlength="200" :disabled="pending" />
    </label>
    <label v-if="!account && !isCredit">
      {{ t('Opening balance (BRL)') }}
      <input
        v-model="openingBalance"
        type="number"
        :min="-maxBalance"
        :max="maxBalance"
        step="0.01"
        :placeholder="t('0.00')"
        inputmode="decimal"
        :disabled="pending"
      />
    </label>
    <label v-for="key in visibleFields" :key="key">
      {{ t(key === 'limit' && isCredit ? 'Credit limit (BRL)' : fields[key].label) }}
      <input
        v-model.number="values[key]"
        :name="key"
        type="number"
        :min="fields[key].min"
        :max="fields[key].max"
        :step="fields[key].step"
        :required="key === 'limit' && isCredit"
        :inputmode="fields[key].step === 1 ? 'numeric' : 'decimal'"
        :disabled="pending"
      />
    </label>
    <p v-if="!account && type === 'credit-card'" class="form-note">
      {{ t('Enter the day of the month, from 1 to 31, for each billing date.') }}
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
        {{ t(pending ? 'Saving…' : account ? 'Save changes' : 'Add account') }}
      </button>
    </div>
  </form>
</template>
