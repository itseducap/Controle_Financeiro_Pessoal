/** Valores monetários são inteiros em centavos, inclusive nos dados de demonstração. */
export type Money = number
export type Tone = 'purple' | 'green' | 'peach'
export type TransactionKind = 'income' | 'expense'
export type ExpenseCategory = 'Housing' | 'Food & groceries' | 'Lifestyle'
export type Category = ExpenseCategory | 'Income'
export type ChartPeriod = 'Month' | 'Week' | 'Year'

export interface Transaction {
  id: string
  name: string
  category: Category
  date: string
  kind: TransactionKind
  amount: Money
}

export type NewTransaction = Omit<Transaction, 'id' | 'date'>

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
  tone: Tone
}

export type NewSavingsGoal = Pick<SavingsGoal, 'name' | 'saved' | 'target'>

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

export type NewAccount = Pick<Account, 'name' | 'description'> & { openingBalance: Money }

export interface SessionUser {
  id: string
  displayName: string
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
  accounts: (Omit<Account, 'tone'> & { id: string; isDefault: boolean })[]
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
