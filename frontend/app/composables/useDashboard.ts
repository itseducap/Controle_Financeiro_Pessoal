import { computed, ref, watch } from 'vue'
import type {
  BudgetCategory,
  ChartPeriod,
  DashboardSnapshot,
  FirstUserRegistration,
  NewAccount,
  NewSavingsGoal,
  NewTransaction,
  Tone,
  Transaction,
  TransactionPage,
} from '~/types/finance'
import { ApiError, apiMessage, createApiClient } from '~/utils/api'
import { financeToday } from '~/utils/format'

const budgetTones: Record<BudgetCategory['name'], Tone> = {
  Housing: 'purple',
  'Food & groceries': 'green',
  Lifestyle: 'peach',
}
const tones: Tone[] = ['purple', 'green', 'peach']

export function useDashboard() {
  const api = createApiClient()
  const snapshot = ref<DashboardSnapshot | null>(null)
  const needsSignIn = ref(false)
  const needsRegistration = ref(false)
  const dashboardLoading = ref(true)
  const dashboardError = ref('')
  const search = ref('')
  const period = ref<ChartPeriod>('Month')
  const referenceMonth = ref(financeToday().slice(0, 7))
  const showAllTransactions = ref(false)
  const listedTransactions = ref<Transaction[]>([])
  const transactionPage = ref(0)
  const hasMoreTransactions = ref(false)
  const transactionsLoading = ref(false)
  const transactionsError = ref('')
  let dashboardRequest = 0
  let transactionRequest = 0

  const listMode = computed(() => Boolean(search.value.trim()) || showAllTransactions.value)
  const monthReady = computed(() => snapshot.value?.month === referenceMonth.value)
  const filteredTransactions = computed(() =>
    listMode.value
      ? listedTransactions.value
      : monthReady.value
        ? (snapshot.value?.recentTransactions ?? [])
        : [],
  )
  const accounts = computed(() =>
    (snapshot.value?.accounts ?? []).map((account, index) => ({
      ...account,
      tone: tones[index % tones.length] ?? 'purple',
    })),
  )
  const budgets = computed(() =>
    (snapshot.value?.budgets ?? []).map((budget) => ({
      ...budget,
      tone: budgetTones[budget.name],
    })),
  )
  const goals = computed(() =>
    (snapshot.value?.goals ?? []).map((goal, index) => ({
      ...goal,
      tone: tones[index % tones.length] ?? 'purple',
    })),
  )
  const chartPoints = computed(() =>
    snapshot.value?.month === referenceMonth.value && snapshot.value.period === period.value
      ? snapshot.value.cashFlow
      : [],
  )

  function resetTransactions() {
    transactionRequest += 1
    listedTransactions.value = []
    transactionPage.value = 0
    hasMoreTransactions.value = false
    transactionsLoading.value = false
    transactionsError.value = ''
  }

  function clearSession(register = false) {
    dashboardRequest += 1
    snapshot.value = null
    needsRegistration.value = register
    needsSignIn.value = !register
    dashboardLoading.value = false
    dashboardError.value = ''
    search.value = ''
    showAllTransactions.value = false
    period.value = 'Month'
    referenceMonth.value = financeToday().slice(0, 7)
    resetTransactions()
    api.clearCsrf()
  }

  function handleExpiredSession(error: unknown) {
    if (error instanceof ApiError && error.details.code === 'registration_required') {
      clearSession(true)
      return true
    }
    if (error instanceof ApiError && error.details.code === 'authentication_required') {
      clearSession()
      return true
    }
    return false
  }

  async function refreshDashboard() {
    const requestId = ++dashboardRequest
    dashboardLoading.value = true
    dashboardError.value = ''
    const query = new URLSearchParams({ period: period.value, month: referenceMonth.value })
    try {
      const data = await api.request<DashboardSnapshot>(`/api/dashboard/?${query}`)
      if (requestId !== dashboardRequest) return
      snapshot.value = data
      needsSignIn.value = false
      needsRegistration.value = false
    } catch (error) {
      if (requestId === dashboardRequest && !handleExpiredSession(error)) {
        dashboardError.value = apiMessage(error, 'Unable to load your dashboard. Try again.')
      }
    } finally {
      if (requestId === dashboardRequest) dashboardLoading.value = false
    }
  }

  async function loadTransactions(page = 1) {
    if (!snapshot.value || !listMode.value) return
    const requestId = ++transactionRequest
    transactionsLoading.value = true
    transactionsError.value = ''
    const query = new URLSearchParams({
      q: search.value.trim(),
      page: String(page),
      month: referenceMonth.value,
    })
    try {
      const result = await api.request<TransactionPage>(`/api/transactions/?${query}`)
      if (requestId !== transactionRequest) return
      listedTransactions.value =
        page === 1 ? result.items : [...listedTransactions.value, ...result.items]
      transactionPage.value = result.page
      hasMoreTransactions.value = result.hasMore
    } catch (error) {
      if (requestId === transactionRequest && !handleExpiredSession(error)) {
        transactionsError.value = apiMessage(error, 'Unable to load transactions. Try again.')
      }
    } finally {
      if (requestId === transactionRequest) transactionsLoading.value = false
    }
  }

  function loadMoreTransactions() {
    if (!transactionsLoading.value && (hasMoreTransactions.value || transactionPage.value === 0)) {
      void loadTransactions(transactionPage.value + 1)
    }
  }

  watch([period, referenceMonth], () => {
    if (snapshot.value) void refreshDashboard()
  })
  watch([search, showAllTransactions, referenceMonth], (_, __, onCleanup) => {
    resetTransactions()
    if (!listMode.value || !snapshot.value) return
    transactionsLoading.value = true
    const timer = setTimeout(() => void loadTransactions(), search.value.trim() ? 200 : 0)
    onCleanup(() => clearTimeout(timer))
  })

  async function signIn(username: string, password: string) {
    await api.write('/api/auth/login/', 'POST', { username, password })
    api.clearCsrf()
    needsSignIn.value = false
    // The next write obtains the token rotated by Django if this request fails.
    void api.refreshCsrf().catch(() => undefined)
    await refreshDashboard()
  }

  async function register(input: FirstUserRegistration) {
    await api.write('/api/auth/register/', 'POST', input)
    api.clearCsrf()
    needsRegistration.value = false
    await refreshDashboard()
  }

  async function signOut() {
    try {
      await api.write('/api/auth/logout/', 'POST')
      clearSession()
    } catch (error) {
      if (!handleExpiredSession(error)) throw error
    }
  }

  async function save(path: string, method: 'POST' | 'PUT', data: unknown) {
    try {
      await api.write(path, method, data)
    } catch (error) {
      handleExpiredSession(error)
      throw error
    }
  }

  async function addTransaction(input: NewTransaction) {
    await save('/api/transactions/', 'POST', input)
    const hadSearch = Boolean(search.value.trim())
    search.value = ''
    if (!hadSearch && showAllTransactions.value) {
      resetTransactions()
      void loadTransactions()
    }
  }

  function addAccount(input: NewAccount) {
    return save('/api/accounts/', 'POST', input)
  }

  function editAccount(id: string, { name, description, limit }: NewAccount) {
    return save(`/api/accounts/${id}/`, 'PUT', { name, description, limit })
  }

  function addGoal(input: NewSavingsGoal) {
    return save('/api/goals/', 'POST', input)
  }

  function updateBudgets(limits: Pick<BudgetCategory, 'name' | 'limit'>[]) {
    return save(`/api/budgets/${snapshot.value?.month}/`, 'PUT', { limits })
  }

  return {
    snapshot,
    needsSignIn,
    needsRegistration,
    dashboardLoading,
    dashboardError,
    search,
    period,
    referenceMonth,
    monthReady,
    showAllTransactions,
    accounts,
    budgets,
    goals,
    chartPoints,
    filteredTransactions,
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
  }
}
