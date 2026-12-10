import type { Money } from '~/types/finance'

const localCalendar = new Intl.DateTimeFormat('en-CA', {
  timeZone: 'America/Sao_Paulo',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
})

export function financeToday() {
  const parts = localCalendar.formatToParts()
  return ['year', 'month', 'day']
    .map((type) => parts.find((part) => part.type === type)?.value)
    .join('-')
}

export function createFinanceFormatters(locale: string) {
  const decimal = new Intl.NumberFormat(locale, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
  const integer = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 })
  const date = new Intl.DateTimeFormat(locale, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    timeZone: 'UTC',
  })
  const percent = new Intl.NumberFormat(locale, { style: 'percent', maximumFractionDigits: 1 })

  return {
    formatMoney: (cents: Money, decimals = true) =>
      `R$ ${(decimals ? decimal : integer).format(cents / 100)}`,
    formatNumber: (cents: Money) => integer.format(cents / 100),
    formatDate: (isoDate: string) => date.format(new Date(`${isoDate}T12:00:00Z`)),
    formatPercent: (value: number) => percent.format(value / 100),
  }
}

export function percentage(value: number, total: number): number {
  return total > 0 ? Math.round((value / total) * 100) : 0
}

/** Limita apenas a barra visual: o percentual textual pode indicar estouro da meta. */
export function progressWidth(value: number, total: number): string {
  return `${Math.min(100, Math.max(0, percentage(value, total)))}%`
}
