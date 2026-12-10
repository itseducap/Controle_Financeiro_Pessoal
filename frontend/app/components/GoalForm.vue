<script setup lang="ts">
import { ref } from 'vue'
import type { NewSavingsGoal } from '~/types/finance'

const { t } = useLanguage()

defineProps<{ pending: boolean; serverErrors: string[] }>()
const emit = defineEmits<{ save: [goal: NewSavingsGoal]; cancel: [] }>()
const name = ref('')
const target = ref<number | string>('')
const saved = ref<number | string>(0)
const error = ref('')

function submit() {
  error.value = ''
  const targetCents = Math.round(Number(target.value) * 100)
  const savedCents = Math.round(Number(saved.value) * 100)
  if (
    !name.value.trim() ||
    !Number.isSafeInteger(targetCents) ||
    !Number.isSafeInteger(savedCents) ||
    targetCents <= 0 ||
    savedCents < 0 ||
    savedCents > targetCents
  ) {
    error.value = 'Enter a name and a positive target. Savings must be between zero and the target.'
    return
  }
  emit('save', { name: name.value.trim(), target: targetCents, saved: savedCents })
}
</script>

<template>
  <form class="demo-form" @submit.prevent="submit">
    <label
      >{{ t('Goal name')
      }}<input v-model="name" required maxlength="45" :placeholder="t('e.g. A new home')"
    /></label>
    <div class="form-columns">
      <label
        >{{ t('Target (BRL)')
        }}<input
          v-model="target"
          type="number"
          min="0.01"
          max="100000000"
          step="0.01"
          required
          :placeholder="t('0.00')" /></label
      ><label
        >{{ t('Already saved (BRL)')
        }}<input
          v-model="saved"
          type="number"
          min="0"
          :max="Number(target) || 100000000"
          step="0.01"
          required
      /></label>
    </div>
    <p v-if="error" role="alert" class="form-error">{{ t(error) }}</p>
    <p v-else-if="serverErrors.length" class="form-error" role="alert">
      {{ serverErrors.map((message) => t(message)).join(' ') }}
    </p>
    <div class="form-actions">
      <button type="button" class="secondary-button" :disabled="pending" @click="emit('cancel')">
        {{ t('Cancel') }}
      </button>
      <button type="submit" class="primary-button" :disabled="pending">
        {{ t(pending ? 'Saving…' : 'Create goal') }}
      </button>
    </div>
  </form>
</template>
