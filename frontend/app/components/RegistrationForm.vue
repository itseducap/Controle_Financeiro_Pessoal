<script setup lang="ts">
import type { FirstUserRegistration } from '~/types/finance'

const props = defineProps<{ pending: boolean; errors: string[] }>()
const emit = defineEmits<{ register: [input: FirstUserRegistration] }>()
const { t } = useLanguage()
const input = reactive<FirstUserRegistration>({
  nome: '',
  cpf: '',
  login: '',
  senha: '',
  email: '',
  telefone: '',
  data_nascimento: '',
})

function submit() {
  if (!props.pending) emit('register', { ...input })
}
</script>

<template>
  <main class="workspace-entry">
    <section class="entry-panel registration-panel" aria-labelledby="registration-heading">
      <img src="/favicon.svg" alt="" class="entry-mark" width="44" height="44" />
      <h1 id="registration-heading">{{ t('Create your Orbit account') }}</h1>
      <form class="demo-form" @submit.prevent="submit">
        <label>
          {{ t('Full name') }}
          <input
            v-model.trim="input.nome"
            autocomplete="name"
            maxlength="150"
            required
            :disabled="pending"
          />
        </label>
        <label>
          CPF
          <input
            v-model.trim="input.cpf"
            inputmode="numeric"
            maxlength="14"
            required
            :disabled="pending"
          />
        </label>
        <div class="form-columns">
          <label>
            {{ t('Username') }}
            <input
              v-model.trim="input.login"
              autocomplete="username"
              maxlength="150"
              :required="!input.email"
              aria-describedby="registration-login-hint"
              :disabled="pending"
            />
          </label>
          <label>
            {{ t('Email') }}
            <input
              v-model.trim="input.email"
              type="email"
              autocomplete="email"
              maxlength="254"
              :required="!input.login"
              aria-describedby="registration-login-hint"
              :disabled="pending"
            />
          </label>
        </div>
        <p id="registration-login-hint" class="form-note">
          {{ t('Enter a username or use your email to sign in.') }}
        </p>
        <label>
          {{ t('Password') }}
          <input
            v-model="input.senha"
            type="password"
            autocomplete="new-password"
            minlength="11"
            maxlength="256"
            required
            aria-describedby="registration-password-hint"
            :disabled="pending"
          />
        </label>
        <p id="registration-password-hint" class="form-note">
          {{ t('Use at least 11 characters.') }}
        </p>
        <div class="form-columns">
          <label>
            {{ t('Phone (optional)') }}
            <input
              v-model.trim="input.telefone"
              type="tel"
              autocomplete="tel"
              maxlength="20"
              :disabled="pending"
            />
          </label>
          <label>
            {{ t('Date of birth (optional)') }}
            <input
              v-model="input.data_nascimento"
              type="date"
              autocomplete="bday"
              :disabled="pending"
            />
          </label>
        </div>
        <p v-if="errors.length" class="form-error" role="alert">
          {{ errors.map((message) => t(message)).join(' ') }}
        </p>
        <button type="submit" class="primary-button" :disabled="pending">
          {{ t(pending ? 'Creating account…' : 'Create account') }}
        </button>
      </form>
    </section>
  </main>
</template>

<style scoped>
.registration-panel {
  width: min(100%, 560px);
}

@media (max-width: 520px) {
  .registration-panel .form-columns {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
