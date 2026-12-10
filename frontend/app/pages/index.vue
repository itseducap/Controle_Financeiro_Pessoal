<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useDashboard } from '~/composables/useDashboard'
import { ApiError, apiMessage } from '~/utils/api'
import { financeToday } from '~/utils/format'
import { accountTypes } from '~/types/finance'
import type { AccountType, ManagedAccount } from '~/types/finance'
import type {
  BudgetCategory,
  FirstUserRegistration,
  NewAccount,
  NewSavingsGoal,
  NewTransaction,
} from '~/types/finance'

const { language, t } = useLanguage()
const preferredLanguage = useCookie<string | null>('orbit-language', { maxAge: 31_536_000 })
if (preferredLanguage.value === 'en-US' || preferredLanguage.value === 'pt-BR') {
  language.value = preferredLanguage.value
}
watch(language, (value) => {
  preferredLanguage.value = value
})
useHead(() => ({
  htmlAttrs: { lang: language.value },
  title: `Orbit — ${t('Personal finance overview')}`,
  meta: [
    {
      name: 'description',
      content: t(
        'A clearer picture of your money. Track transactions, budgets, and savings with Orbit.',
      ),
    },
  ],
}))

type Modal = 'transaction' | 'goal' | 'budget' | 'add-account' | 'notifications' | 'settings'
const accountFilter = ref<AccountType | 'all'>('all')
const editingAccount = ref<ManagedAccount | null>(null)
const modal = ref<Modal | null>(null)
const mobileOpen = ref(false)
const activeSection = ref('overview')
const accountsPage = computed(() => activeSection.value === 'accounts')
const sectionLabel = computed(
  () => activeSection.value.charAt(0).toUpperCase() + activeSection.value.slice(1),
)
const toast = ref('')
const saving = ref(false)
const saveErrors = ref<string[]>([])
const signingIn = ref(false)
const signInError = ref('')
const registering = ref(false)
const registrationErrors = ref<string[]>([])
let toastTimeout: ReturnType<typeof setTimeout> | undefined
let modalTrigger: HTMLElement | null = null
const modalTitles: Record<Modal, string> = {
  transaction: 'Add transaction',
  goal: 'New savings goal',
  budget: 'Manage monthly budget',
  'add-account': 'Add account',
  notifications: 'Notifications',
  settings: 'Workspace settings',
}

const {
  snapshot,
  needsSignIn,
  needsRegistration,
  dashboardLoading,
  dashboardError,
  budgets,
  goals,
  accounts,
  search,
  period,
  referenceMonth,
  monthReady,
  showAllTransactions,
  filteredTransactions,
  chartPoints,
  hasMoreTransactions,
  transactionsLoading,
  transactionsError,
  loadMoreTransactions,
  refreshDashboard,
  signIn,
  register,
  signOut,
  addTransaction,
  addAccount,
  editAccount,
  addGoal,
  updateBudgets,
} = useDashboard()

const visibleAccounts = computed(() =>
  accountFilter.value === 'all'
    ? accounts.value
    : accounts.value.filter((account) => account.type === accountFilter.value),
)
const selectedType = computed(() => accountTypes.find(({ value }) => value === accountFilter.value))

const monthFormatter = computed(
  () =>
    new Intl.DateTimeFormat(language.value, {
      month: 'long',
      year: 'numeric',
      timeZone: 'UTC',
    }),
)
const monthLabel = computed(() =>
  monthFormatter.value.format(new Date(`${referenceMonth.value}-01T00:00:00Z`)),
)
const currentMonth = financeToday().slice(0, 7)
function changeMonth(event: Event) {
  const input = event.currentTarget as HTMLInputElement
  const { value } = input
  if (/^[0-9]{4}-(0[1-9]|1[0-2])$/.test(value) && value >= '0001-01' && value <= currentMonth) {
    referenceMonth.value = value
  } else {
    input.value = referenceMonth.value
  }
}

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
  if (!modal.value && document.activeElement instanceof HTMLElement) {
    if (!document.activeElement.closest('dialog')) modalTrigger = document.activeElement
  }
  editingAccount.value = null
  saveErrors.value = []
  modal.value = nextModal
}

function restoreModalFocus() {
  if (modal.value) return
  const trigger = modalTrigger
  modalTrigger = null
  if (trigger?.isConnected && getComputedStyle(trigger).visibility !== 'hidden') {
    trigger.focus({ preventScroll: true })
  } else {
    document.querySelector<HTMLElement>('.mobile-menu')?.focus({ preventScroll: true })
  }
}

function closeModal() {
  if (!saving.value) modal.value = null
}

function selectSection(section: string) {
  mobileOpen.value = false
  if (activeSection.value === section) return
  activeSection.value = section
  search.value = ''
  showAllTransactions.value = section === 'transactions'
  window.scrollTo(0, 0)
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

async function submitRegistration(input: FirstUserRegistration) {
  if (registering.value) return
  registering.value = true
  registrationErrors.value = []
  try {
    await register(input)
  } catch (error) {
    if (error instanceof ApiError && error.details.code === 'registration_closed') {
      await refreshDashboard()
      signInError.value = error.message
    } else {
      registrationErrors.value =
        error instanceof ApiError && error.details.fields
          ? Object.values(error.details.fields)
          : [apiMessage(error, 'Unable to create your account. Try again.')]
    }
  } finally {
    registering.value = false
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
  if (editingAccount.value) {
    const id = editingAccount.value.id
    void submitSave(() => editAccount(id, account), 'Account updated.')
    return
  }
  if (accountsPage.value && accountFilter.value !== 'all') {
    void submitSave(async () => {
      await addAccount(account)
      accountFilter.value = account.type
    }, 'Account added.')
    return
  }
  void submitSave(() => addAccount(account), 'Account added.')
}

function openEditAccount(account: ManagedAccount) {
  openModal('add-account')
  editingAccount.value = account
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
  <RegistrationForm
    v-if="needsRegistration"
    :pending="registering"
    :errors="registrationErrors"
    @register="submitRegistration"
  />
  <SignInForm
    v-else-if="needsSignIn"
    :pending="signingIn"
    :error="signInError"
    @sign-in="submitLogin"
  />
  <main v-else-if="!snapshot" class="workspace-entry">
    <section class="entry-panel" aria-labelledby="load-heading">
      <h1 id="load-heading">Orbit</h1>
      <p v-if="dashboardError" class="form-error" role="alert">{{ t(dashboardError) }}</p>
      <p v-else class="form-note" role="status">{{ t('Loading your dashboard…') }}</p>
      <button v-if="dashboardError" type="button" class="primary-button" @click="refreshDashboard">
        {{ t('Try again') }}
      </button>
    </section>
  </main>
  <div v-else class="dashboard-shell" :class="{ 'accounts-shell': accountsPage }">
    <a href="#main-content" class="skip-link">{{ t('Skip to main content') }}</a>
    <AppSidebar
      :mobile-open="mobileOpen"
      :active-section="activeSection"
      :display-name="displayName"
      :initials="initials"
      @navigate="selectSection"
      @close="mobileOpen = false"
      @settings="openSettings"
    />
    <nav v-if="accountsPage" class="account-type-nav" :aria-label="t('Account types')">
      <h2>{{ t('Account types') }}</h2>
      <button type="button" :aria-pressed="accountFilter === 'all'" @click="accountFilter = 'all'">
        {{ t('All accounts') }}
      </button>
      <button
        v-for="type in accountTypes"
        :key="type.value"
        type="button"
        :aria-pressed="accountFilter === type.value"
        @click="accountFilter = type.value"
      >
        {{ t(type.label) }}
      </button>
    </nav>
    <main id="main-content" class="main-content">
      <AppTopbar
        v-model:search="search"
        :section-label="t(sectionLabel)"
        :show-search="activeSection === 'overview' || activeSection === 'transactions'"
        :mobile-open="mobileOpen"
        :display-name="displayName"
        :initials="initials"
        @toggle-menu="mobileOpen = !mobileOpen"
        @notifications="openModal('notifications')"
      />
      <Transition name="section">
        <div :key="activeSection">
          <AccountsPanel
            v-if="accountsPage"
            :accounts="visibleAccounts"
            :filter-label="selectedType?.label"
            :error="dashboardError"
            @add="openModal('add-account')"
            @edit="openEditAccount"
            @retry="refreshDashboard"
          />
          <template v-else>
            <section class="page-heading" aria-labelledby="page-title">
              <div>
                <h1 id="page-title">
                  {{
                    t(
                      activeSection === 'overview'
                        ? 'Your money. A clearer picture.'
                        : sectionLabel,
                    )
                  }}
                </h1>
                <p v-if="activeSection === 'overview'">
                  {{
                    t('Welcome back, {name}. Here’s your overview for the selected month.', {
                      name: displayName,
                    })
                  }}
                </p>
              </div>
              <div class="heading-actions">
                <input
                  class="month-label"
                  type="month"
                  :aria-label="t('Reference month')"
                  :title="t('Change reference month')"
                  :value="referenceMonth"
                  min="0001-01"
                  :max="currentMonth"
                  placeholder="YYYY-MM"
                  @change="changeMonth"
                />
                <button
                  v-if="activeSection === 'overview' || activeSection === 'transactions'"
                  class="primary-button"
                  @click="openModal('transaction')"
                >
                  <AppIcon name="plus" :size="16" />{{ t('Add transaction') }}
                </button>
              </div>
            </section>
            <div v-if="dashboardError" class="dashboard-notice" role="alert">
              <span>{{ t(dashboardError) }}</span>
              <button type="button" class="text-button" @click="refreshDashboard">
                {{ t('Retry refresh') }}
              </button>
            </div>
            <p v-if="!monthReady && dashboardLoading" class="form-note" role="status">
              {{ t('Loading the selected month…') }}
            </p>
            <SummaryCards
              v-if="monthReady && activeSection === 'overview'"
              :balance="snapshot.summary.balance"
              :income="snapshot.summary.income"
              :expenses="snapshot.summary.expenses"
              :net-cash-flow="snapshot.summary.netCashFlow"
              :remaining-budget="snapshot.summary.remainingBudget"
              :income-growth="snapshot.summary.incomeGrowth"
              :account-count="accounts.filter((account) => account.balance !== null).length"
            />
            <div v-if="monthReady" :class="{ 'dashboard-grid': activeSection === 'overview' }">
              <CashFlowChart
                v-if="activeSection === 'overview' || activeSection === 'reports'"
                v-model:period="period"
                :points="chartPoints"
                :net-cash-flow="snapshot.summary.netCashFlow"
                :loading="dashboardLoading && snapshot.period !== period"
              />
              <MonthlyBudget
                v-if="activeSection === 'overview' || activeSection === 'budgets'"
                :categories="budgets"
                :spent="snapshot.summary.expenses"
                :limit="snapshot.summary.budgetLimit"
                @manage="openModal('budget')"
              />
              <TransactionTable
                v-if="activeSection === 'overview' || activeSection === 'transactions'"
                :dedicated="activeSection === 'transactions'"
                :transactions="filteredTransactions"
                :expanded="showAllTransactions"
                :searching="Boolean(search.trim())"
                :loading="transactionsLoading"
                :error="transactionsError"
                :has-more="hasMoreTransactions"
                @toggle-all="showAllTransactions = !showAllTransactions"
                @load-more="loadMoreTransactions"
              />
              <SavingsGoals
                v-if="activeSection === 'overview' || activeSection === 'goals'"
                :goals="goals"
                @create="openModal('goal')"
              />
            </div>
            <footer class="dashboard-footer">
              <span>{{ t('All amounts in BRL') }}</span>
            </footer>
          </template>
        </div>
      </Transition>
    </main>
    <Transition name="dialog" mode="out-in" @after-leave="restoreModalFocus">
      <BaseModal
        v-if="modal"
        :key="modal"
        :title="t(modal === 'add-account' && editingAccount ? 'Edit account' : modalTitles[modal])"
        :busy="saving"
        @close="closeModal"
      >
        <AccountForm
          v-if="modal === 'add-account'"
          :initial-type="accountsPage ? selectedType?.value : undefined"
          :account="editingAccount"
          :pending="saving"
          :server-errors="saveErrors"
          @save="saveAccount"
          @cancel="accountsPage ? closeModal() : openSettings()"
        />
        <TransactionForm
          v-else-if="modal === 'transaction'"
          :accounts="accounts"
          :goals="goals"
          :reference-month="referenceMonth"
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
        <div v-else-if="modal === 'notifications'" class="information-content">
          <span class="goal-icon text-green"><AppIcon name="check" /></span>
          <h3>{{ t('You’re all caught up.') }}</h3>
          <p>{{ t('There are no notifications to display.') }}</p>
        </div>
        <div v-else-if="modal === 'settings'" class="settings-content">
          <dl>
            <div class="demo-form">
              <dt>
                <label for="orbit-language">{{ t('Language') }}</label>
              </dt>
              <dd>
                <OrbitSelect
                  id="orbit-language"
                  v-model="language"
                  :label="t('Language')"
                  :options="[
                    { value: 'pt-BR', lang: 'pt-BR', label: 'Português (Brasil)' },
                    { value: 'en-US', lang: 'en-US', label: 'English' },
                  ]"
                />
              </dd>
            </div>
            <div>
              <dt>{{ t('Currency') }}</dt>
              <dd>{{ t('Brazilian real (BRL)') }}</dd>
            </div>
            <div>
              <dt>{{ t('Appearance') }}</dt>
              <dd>{{ t('Orbit blue') }}</dd>
            </div>
            <div>
              <dt>{{ t('Reference month') }}</dt>
              <dd>{{ monthLabel }}</dd>
            </div>
          </dl>
          <p v-if="saveErrors.length" class="form-error" role="alert">
            {{ saveErrors.map((message) => t(message)).join(' ') }}
          </p>
          <div class="form-actions">
            <button type="button" class="secondary-button" :disabled="saving" @click="submitLogout">
              {{ t(saving ? 'Signing out…' : 'Sign out') }}
            </button>
            <button
              type="button"
              class="primary-button"
              :disabled="saving"
              @click="openModal('add-account')"
            >
              <AppIcon name="plus" :size="16" />{{ t('Add account') }}
            </button>
          </div>
        </div>
      </BaseModal>
    </Transition>
    <div class="toast-region" role="status" aria-live="polite">
      <Transition name="toast">
        <div v-if="toast" class="toast"><AppIcon name="check" :size="18" />{{ t(toast) }}</div>
      </Transition>
    </div>
  </div>
</template>
