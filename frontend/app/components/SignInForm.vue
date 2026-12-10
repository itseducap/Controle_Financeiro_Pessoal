<script setup lang="ts">
import { ref } from 'vue'

const { t } = useLanguage()

defineProps<{ pending: boolean; error: string }>()
const emit = defineEmits<{ signIn: [username: string, password: string] }>()
const username = ref('')
const password = ref('')

function submit() {
  emit('signIn', username.value.trim(), password.value)
  password.value = ''
}
</script>

<template>
  <main class="workspace-entry">
    <section class="entry-panel" aria-labelledby="sign-in-heading">
      <img src="/favicon.svg" alt="" class="entry-mark" width="44" height="44" />
      <h1 id="sign-in-heading">{{ t('Sign in to Orbit') }}</h1>
      <form class="demo-form" @submit.prevent="submit">
        <label>
          {{ t('Username') }}
          <input
            v-model="username"
            autocomplete="username"
            maxlength="150"
            required
            :disabled="pending"
          />
        </label>
        <label>
          {{ t('Password') }}
          <input
            v-model="password"
            type="password"
            autocomplete="current-password"
            required
            :disabled="pending"
          />
        </label>
        <p v-if="error" class="form-error" role="alert">{{ t(error) }}</p>
        <button type="submit" class="primary-button" :disabled="pending">
          {{ t(pending ? 'Signing in…' : 'Sign in') }}
        </button>
      </form>
    </section>
  </main>
</template>
