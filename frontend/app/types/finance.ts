/** Valores monetários são inteiros em centavos, inclusive nos dados de demonstração. */
export type Money = number
export type Tone = 'purple' | 'green' | 'peach'
export type TransactionKind = 'income' | 'expense' | 'transfer' | 'bill-payment'
export type ExpenseCategory = 'Housing' | 'Food & groceries' | 'Lifestyle'
export type Category = ExpenseCategory | 'Income' | 'Transfer' | 'Credit card bill payment'
export type ChartPeriod = 'Month' | 'Week' | 'Year'

export interface Transaction {
  id: string
  name: string
  category: Category
  date: string
  kind: TransactionKind
  amount: Money
  goal?: Pick<SavingsGoal, 'id' | 'name'> | null
}

export type NewTransaction = Pick<Transaction, 'name' | 'amount' | 'date'> &
  (
    | { kind: 'income'; category: 'Income'; accountId: string }
    | { kind: 'expense'; category: ExpenseCategory; accountId: string }
    | { kind: 'transfer'; sourceAccountId: string; destinationAccountId: string; goalId?: string }
    | { kind: 'bill-payment'; sourceAccountId: string; destinationAccountId: string }
  )

export interface BudgetCategory {
  name: ExpenseCategory
  spent: Money
  limit: Money
  tone: Tone
}

export interface SavingsGoal {
  id: string
  name: string
  description: string
  saved: Money
  target: Money
  accountId: string
  accountName: string
  tone: Tone
}

export type NewSavingsGoal = Pick<SavingsGoal, 'name' | 'target'>

export interface CashFlowPoint {
  label: string
  income: Money
  expenses: Money
}

export interface Account {
  name: string
  description: string
  balance: Money
  tone: Tone
}

export const accountTypes = [
  { value: 'wallet', label: 'Wallet' },
  { value: 'checking', label: 'Checking' },
  { value: 'savings', label: 'Savings' },
  { value: 'credit-card', label: 'Credit card' },
  { value: 'investment', label: 'Investment' },
  { value: 'other', label: 'Other' },
] as const

export type AccountType = (typeof accountTypes)[number]['value']
export type AccountTypeDetails = {
  limit?: Money
  yieldRate?: number
  statementClosingDay?: number
  statementDueDay?: number
}
export type ManagedAccount = Omit<Account, 'tone' | 'balance'> & {
  id: string
  isDefault: boolean
  type: AccountType
  balance: Money | null
  creditLimit?: Money | null
  availableCredit?: Money | null
  billDue?: Money
}
export type NewAccount = Pick<ManagedAccount, 'name' | 'description' | 'type'> & {
  openingBalance?: Money
} & AccountTypeDetails

export interface SessionUser {
  id: string
  displayName: string
}

export interface FirstUserRegistration {
  nome: string
  cpf: string
  login: string
  senha: string
  email: string
  telefone: string
  data_nascimento: string
}

export interface DashboardSnapshot {
  user: SessionUser
  month: string
  period: ChartPeriod
  summary: {
    balance: Money
    income: Money
    expenses: Money
    netCashFlow: Money
    budgetLimit: Money
    remainingBudget: Money
    incomeGrowth: number | null
  }
  accounts: ManagedAccount[]
  budgets: Omit<BudgetCategory, 'tone'>[]
  goals: Omit<SavingsGoal, 'tone'>[]
  cashFlow: CashFlowPoint[]
  recentTransactions: Transaction[]
}

export interface TransactionPage {
  items: Transaction[]
  page: number
  hasMore: boolean
}
