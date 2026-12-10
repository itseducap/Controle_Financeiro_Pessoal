<script setup lang="ts">
import { computed } from 'vue'
import { accountTypes, type ManagedAccount } from '~/types/finance'

const { t } = useLanguage()
const { formatMoney } = useFinanceFormat()

const props = defineProps<{
  accounts: ManagedAccount[]
  filterLabel?: string
  error: string
}>()
const emit = defineEmits<{ add: []; retry: []; edit: [account: ManagedAccount] }>()
const total = computed(() => props.accounts.reduce((sum, account) => sum + account.balance, 0))
</script>

<template>
  <section aria-labelledby="accounts-title">
    <header class="page-heading">
      <div>
        <h1 id="accounts-title">{{ t('Accounts') }}</h1>
        <p>{{ t('View balances and manage your accounts.') }}</p>
      </div>
      <button type="button" class="primary-button" @click="emit('add')">
        <AppIcon name="plus" :size="16" />{{ t('Add account') }}
      </button>
    </header>
    <div v-if="error" class="dashboard-notice" role="alert">
      <span>{{ error }}</span>
      <button type="button" class="text-button" @click="emit('retry')">
        {{ t('Retry refresh') }}
      </button>
    </div>
    <div class="account-ledger">
      <div class="account-total">
        <h2>{{ t(filterLabel ?? 'All accounts') }}</h2>
        <strong>{{ formatMoney(total) }}</strong>
      </div>
      <p v-if="!accounts.length" class="form-note">
        {{ t('No accounts in this view. Add one to get started.') }}
      </p>
      <TransitionGroup tag="ul" name="result" class="account-list">
        <li v-for="account in accounts" :key="account.id" class="account-row">
          <span class="goal-icon text-purple"><AppIcon name="accounts" /></span>
          <div>
            <h3>{{ account.name }}</h3>
            <p>
              {{ t(accountTypes.find(({ value }) => value === account.type)?.label) }}
              <template v-if="account.isDefault"> · {{ t('Default account') }}</template>
            </p>
            <p v-if="account.description">{{ account.description }}</p>
          </div>
          <strong>{{ formatMoney(account.balance) }}</strong>
          <button
            type="button"
            class="text-button"
            :aria-label="t('Edit {name}', { name: account.name })"
            @click="emit('edit', account)"
          >
            {{ t('Edit') }}
          </button>
        </li>
      </TransitionGroup>
    </div>
  </section>
</template>
