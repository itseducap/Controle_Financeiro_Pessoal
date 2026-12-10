<script setup lang="ts">
import { ref } from 'vue'
import type { NewSavingsGoal } from '~/types/finance'

const { t } = useLanguage()

const props = defineProps<{ pending: boolean; serverErrors: string[] }>()
const emit = defineEmits<{ save: [goal: NewSavingsGoal]; cancel: [] }>()
const name = ref('')
const target = ref<number | string>('')
const error = ref('')

function submit() {
  if (props.pending) return
  error.value = ''
  const targetCents = Math.round(Number(target.value) * 100)
  if (
    !name.value.trim() ||
    !Number.isSafeInteger(targetCents) ||
    targetCents <= 0 ||
    targetCents > 10_000_000_000
  ) {
    error.value = 'Enter a goal name and a valid savings target.'
    return
  }
  emit('save', { name: name.value.trim(), target: targetCents })
}
</script>

<template>
  <form class="demo-form" @submit.prevent="submit">
    <label
      >{{ t('Goal name')
      }}<input v-model="name" required maxlength="45" :placeholder="t('e.g. A new home')"
    /></label>
    <label
      >{{ t('Target (BRL)')
      }}<input
        v-model="target"
        type="number"
        min="0.01"
        max="100000000"
        step="0.01"
        required
        :placeholder="t('0.00')"
    /></label>
    <p class="form-note">
      {{
        t(
          'Orbit creates a savings account for this goal. Transfer money to that account and select the goal to add to its progress.',
        )
      }}
    </p>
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
