<script setup lang="ts">
import { ref } from 'vue'
import type { NewAccount } from '~/types/finance'

const props = defineProps<{ pending: boolean; serverErrors: string[] }>()
const emit = defineEmits<{ save: [account: NewAccount]; cancel: [] }>()
const name = ref('')
const description = ref('')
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
  emit('save', { name: cleanName, description: description.value.trim(), openingBalance: cents })
}
</script>

<template>
  <form class="demo-form" @submit.prevent="submit">
    <label>
      Account name
      <input
        v-model="name"
        required
        maxlength="100"
        placeholder="e.g. Savings"
        :disabled="pending"
      />
    </label>
    <label>
      Description (optional)
      <input v-model="description" maxlength="200" :disabled="pending" />
    </label>
    <label>
      Opening balance (BRL)
      <input
        v-model="openingBalance"
        type="number"
        :min="-maxBalance"
        :max="maxBalance"
        step="0.01"
        placeholder="0.00"
        inputmode="decimal"
        :disabled="pending"
      />
    </label>
    <p v-if="error" class="form-error" role="alert">{{ error }}</p>
    <p v-else-if="serverErrors.length" class="form-error" role="alert">
      {{ serverErrors.join(' ') }}
    </p>
    <div class="form-actions">
      <button type="button" class="secondary-button" :disabled="pending" @click="emit('cancel')">
        Cancel
      </button>
      <button type="submit" class="primary-button" :disabled="pending">
        {{ pending ? 'Saving…' : 'Add account' }}
      </button>
    </div>
  </form>
</template>
