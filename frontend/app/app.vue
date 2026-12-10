<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useDashboard } from '~/composables/useDashboard'
import { ApiError, apiMessage } from '~/utils/api'
import { formatMoney } from '~/utils/format'
import type { BudgetCategory, NewAccount, NewSavingsGoal, NewTransaction } from '~/types/finance'

type Modal =
  'transaction' | 'goal' | 'budget' | 'accounts' | 'add-account' | 'notifications' | 'settings'
const modal = ref<Modal | null>(null)
const mobileOpen = ref(false)
const activeSection = ref('overview')
const toast = ref('')
const saving = ref(false)
const saveErrors = ref<string[]>([])
const signingIn = ref(false)
const signInError = ref('')
let toastTimeout: ReturnType<typeof setTimeout> | undefined
const modalTitles: Record<Modal, string> = {
  transaction: 'Add transaction',
  goal: 'New savings goal',
  budget: 'Manage monthly budget',
  accounts: 'Your accounts',
  'add-account': 'Add account',
  notifications: 'Notifications',
  settings: 'Workspace settings',
}

const {
  snapshot,
  needsSignIn,
  dashboardLoading,
  dashboardError,
  budgets,
  goals,
  accounts,
  search,
  period,
  showAllTransactions,
  filteredTransactions,
  chartPoints,
  hasMoreTransactions,
  transactionsLoading,
  transactionsError,
  loadMoreTransactions,
  refreshDashboard,
  signIn,
  signOut,
  addTransaction,
  addAccount,
  addGoal,
  updateBudgets,
} = useDashboard()

const monthFormatter = new Intl.DateTimeFormat('en-US', {
  month: 'long',
  year: 'numeric',
  timeZone: 'UTC',
})
const monthLabel = computed(() =>
  snapshot.value ? monthFormatter.format(new Date(`${snapshot.value.month}-01T00:00:00Z`)) : '',
)
const displayName = computed(() => snapshot.value?.user.displayName ?? '')
const initials = computed(() =>
  displayName.value
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part.charAt(0))
    .join('')
    .toUpperCase(),
)

function openModal(nextModal: Modal) {
  saveErrors.value = []
  modal.value = nextModal
}

function closeModal() {
  if (!saving.value) modal.value = null
}

function navigate(section: string) {
  mobileOpen.value = false
  if (section === 'accounts') {
    openModal('accounts')
    return
  }
  activeSection.value = section
  if (section === 'transactions') showAllTransactions.value = true
  document.getElementById(section)?.scrollIntoView({
    behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
    block: 'start',
  })
}

function confirmAction(message: string) {
  modal.value = null
  toast.value = message
  clearTimeout(toastTimeout)
  toastTimeout = setTimeout(() => {
    toast.value = ''
  }, 4500)
}

function openSettings() {
  openModal('settings')
  mobileOpen.value = false
}

async function submitLogin(username: string, password: string) {
  if (signingIn.value) return
  signingIn.value = true
  signInError.value = ''
  try {
    await signIn(username, password)
  } catch (error) {
    signInError.value = apiMessage(error, 'Unable to sign in. Try again.')
  } finally {
    signingIn.value = false
  }
}

async function submitSave(write: () => Promise<unknown>, message: string) {
  if (saving.value) return
  saving.value = true
  saveErrors.value = []
  try {
    await write()
    confirmAction(message)
    void refreshDashboard()
  } catch (error) {
    saveErrors.value =
      error instanceof ApiError && error.details.fields
        ? Object.values(error.details.fields)
        : [apiMessage(error, 'Unable to save your changes. Try again.')]
  } finally {
    saving.value = false
  }
}

function saveTransaction(transaction: NewTransaction) {
  void submitSave(() => addTransaction(transaction), 'Transaction added.')
}

function saveGoal(goal: NewSavingsGoal) {
  void submitSave(() => addGoal(goal), 'Savings goal created.')
}

function saveAccount(account: NewAccount) {
  void submitSave(() => addAccount(account), 'Account added.')
}

function saveBudget(limits: Pick<BudgetCategory, 'name' | 'limit'>[]) {
  void submitSave(() => updateBudgets(limits), 'Budget limits updated.')
}

async function submitLogout() {
  if (saving.value) return
  saving.value = true
  saveErrors.value = []
  try {
    await signOut()
  } catch (error) {
    saveErrors.value = [apiMessage(error, 'Unable to sign out. Try again.')]
  } finally {
    saving.value = false
  }
}

watch(needsSignIn, (required) => {
  if (!required) return
  modal.value = null
  mobileOpen.value = false
  activeSection.value = 'overview'
  toast.value = ''
  signInError.value = ''
})
onMounted(refreshDashboard)
onUnmounted(() => clearTimeout(toastTimeout))
</script>

<template>
  <SignInForm v-if="needsSignIn" :pending="signingIn" :error="signInError" @sign-in="submitLogin" />
  <main v-else-if="!snapshot" class="workspace-entry">
    <section class="entry-panel" aria-labelledby="load-heading">
      <h1 id="load-heading">Orbit</h1>
      <p v-if="dashboardError" class="form-error" role="alert">{{ dashboardError }}</p>
      <p v-else class="form-note" role="status">Loading your dashboard…</p>
      <button v-if="dashboardError" type="button" class="primary-button" @click="refreshDashboard">
        Try again
      </button>
    </section>
  </main>
  <div v-else class="dashboard-shell">
    <a href="#main-content" class="skip-link">Skip to main content</a>
    <AppSidebar
      :mobile-open="mobileOpen"
      :active-section="activeSection"
      :display-name="displayName"
      :initials="initials"
      @navigate="navigate"
      @close="mobileOpen = false"
      @settings="openSettings"
    />
    <main id="main-content" class="main-content">
      <AppTopbar
        v-model:search="search"
        :mobile-open="mobileOpen"
        :display-name="displayName"
        :initials="initials"
        @toggle-menu="mobileOpen = !mobileOpen"
        @notifications="openModal('notifications')"
      />
      <section id="overview" class="page-heading" aria-labelledby="page-title">
        <div>
          <h1 id="page-title">Your money. A clearer picture.</h1>
          <p>Welcome back, {{ displayName }}. Here’s where you stand this month.</p>
        </div>
        <div class="heading-actions">
          <span class="month-label">{{ monthLabel }}</span>
          <button class="primary-button" @click="openModal('transaction')">
            <AppIcon name="plus" :size="16" />Add transaction
          </button>
        </div>
      </section>
      <div v-if="dashboardError" class="dashboard-notice" role="alert">
        <span>{{ dashboardError }}</span>
        <button type="button" class="text-button" @click="refreshDashboard">Retry refresh</button>
      </div>
      <SummaryCards
        :balance="snapshot.summary.balance"
        :income="snapshot.summary.income"
        :expenses="snapshot.summary.expenses"
        :net-cash-flow="snapshot.summary.netCashFlow"
        :remaining-budget="snapshot.summary.remainingBudget"
        :income-growth="snapshot.summary.incomeGrowth"
        :account-count="accounts.length"
      />
      <div class="dashboard-grid">
        <CashFlowChart
          v-model:period="period"
          :points="chartPoints"
          :net-cash-flow="snapshot.summary.netCashFlow"
          :loading="dashboardLoading && snapshot.period !== period"
        />
        <MonthlyBudget
          :categories="budgets"
          :spent="snapshot.summary.expenses"
          :limit="snapshot.summary.budgetLimit"
          @manage="openModal('budget')"
        />
        <TransactionTable
          :transactions="filteredTransactions"
          :expanded="showAllTransactions"
          :searching="Boolean(search.trim())"
          :loading="transactionsLoading"
          :error="transactionsError"
          :has-more="hasMoreTransactions"
          @toggle-all="showAllTransactions = !showAllTransactions"
          @load-more="loadMoreTransactions"
        />
        <SavingsGoals :goals="goals" @create="openModal('goal')" />
      </div>
      <footer class="dashboard-footer">
        <span>All amounts in BRL</span>
      </footer>
    </main>
    <BaseModal
      v-if="modal"
      :key="modal"
      :title="modalTitles[modal]"
      :busy="saving"
      @close="closeModal"
    >
      <AccountForm
        v-if="modal === 'add-account'"
        :pending="saving"
        :server-errors="saveErrors"
        @save="saveAccount"
        @cancel="openSettings"
      />
      <TransactionForm
        v-else-if="modal === 'transaction'"
        :pending="saving"
        :server-errors="saveErrors"
        @save="saveTransaction"
        @cancel="closeModal"
      />
      <GoalForm
        v-else-if="modal === 'goal'"
        :pending="saving"
        :server-errors="saveErrors"
        @save="saveGoal"
        @cancel="closeModal"
      />
      <BudgetForm
        v-else-if="modal === 'budget'"
        :categories="budgets"
        :pending="saving"
        :server-errors="saveErrors"
        @save="saveBudget"
        @cancel="closeModal"
      />
      <div v-else-if="modal === 'accounts'" class="account-list">
        <p v-if="!accounts.length" class="form-note">Add your first account in Settings.</p>
        <div v-for="account in accounts" :key="account.id" class="account-row">
          <span class="goal-icon" :class="`text-${account.tone}`"><AppIcon name="accounts" /></span>
          <div>
            <h3>{{ account.name }}</h3>
            <p v-if="account.description">{{ account.description }}</p>
            <p v-if="account.isDefault">Default for new transactions</p>
          </div>
          <strong>{{ formatMoney(account.balance) }}</strong>
        </div>
        <div class="account-total">
          <span>Total balance</span><strong>{{ formatMoney(snapshot.summary.balance) }}</strong>
        </div>
      </div>
      <div v-else-if="modal === 'notifications'" class="information-content">
        <span class="goal-icon text-green"><AppIcon name="check" /></span>
        <h3>You’re all caught up.</h3>
        <p>There are no notifications to display.</p>
      </div>
      <div v-else-if="modal === 'settings'" class="settings-content">
        <dl>
          <div>
            <dt>Currency</dt>
            <dd>Brazilian real (BRL)</dd>
          </div>
          <div>
            <dt>Appearance</dt>
            <dd>Orbit dark</dd>
          </div>
          <div>
            <dt>Reference month</dt>
            <dd>{{ monthLabel }}</dd>
          </div>
        </dl>
        <p v-if="saveErrors.length" class="form-error" role="alert">{{ saveErrors.join(' ') }}</p>
        <div class="form-actions">
          <button type="button" class="secondary-button" :disabled="saving" @click="submitLogout">
            {{ saving ? 'Signing out…' : 'Sign out' }}
          </button>
          <button
            type="button"
            class="primary-button"
            :disabled="saving"
            @click="openModal('add-account')"
          >
            <AppIcon name="plus" :size="16" />Add account
          </button>
        </div>
      </div>
    </BaseModal>
    <div class="toast-region" role="status" aria-live="polite">
      <div v-if="toast" class="toast"><AppIcon name="check" :size="18" />{{ toast }}</div>
    </div>
  </div>
</template>
