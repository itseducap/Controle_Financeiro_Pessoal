<script setup lang="ts">
import { ref } from 'vue'
import type { BudgetCategory } from '~/types/finance'

const { t } = useLanguage()

const props = defineProps<{
  categories: BudgetCategory[]
  pending: boolean
  serverErrors: string[]
}>()
const emit = defineEmits<{ save: [limits: Pick<BudgetCategory, 'name' | 'limit'>[]]; cancel: [] }>()
const limits = ref(
  props.categories.map((item) => ({ name: item.name, value: item.limit ? item.limit / 100 : '' })),
)
const error = ref('')

function submit() {
  error.value = ''
  const values = limits.value.map((item) => ({
    name: item.name,
    limit: Math.round(Number(item.value) * 100),
  }))
  if (values.some((item) => !Number.isSafeInteger(item.limit) || item.limit <= 0)) {
    error.value = 'Each category needs a positive budget.'
    return
  }
  emit('save', values)
}
</script>

<template>
  <form class="demo-form" @submit.prevent="submit">
    <p class="form-note">{{ t('Set a monthly spending limit in BRL for each category.') }}</p>
    <label v-for="limit in limits" :key="limit.name"
      >{{ t(limit.name)
      }}<input v-model="limit.value" type="number" min="0.01" max="1000000" step="0.01" required
    /></label>
    <p v-if="error" role="alert" class="form-error">{{ t(error) }}</p>
    <p v-else-if="serverErrors.length" class="form-error" role="alert">
      {{ serverErrors.map((message) => t(message)).join(' ') }}
    </p>
    <div class="form-actions">
      <button type="button" class="secondary-button" :disabled="pending" @click="emit('cancel')">
        {{ t('Cancel') }}
      </button>
      <button type="submit" class="primary-button" :disabled="pending">
        {{ t(pending ? 'Saving…' : 'Save budget') }}
      </button>
    </div>
  </form>
</template>
