<script setup lang="ts">
import { ref } from 'vue'
import {
  accountTypes,
  type AccountType,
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
const openingBalance = ref<number | string>('')
const error = ref('')
const maxBalance = 100_000_000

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
  emit('save', {
    name: cleanName,
    description: description.value.trim(),
    openingBalance: cents,
    type: type.value,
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
    <label v-if="!account">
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
