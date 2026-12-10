import { createFinanceFormatters } from '~/utils/format'

export function useFinanceFormat() {
  const { language } = useLanguage()
  const format = computed(() => createFinanceFormatters(language.value))

  return {
    formatMoney: (value: number, decimals = true) => format.value.formatMoney(value, decimals),
    formatNumber: (value: number) => format.value.formatNumber(value),
    formatDate: (value: string) => format.value.formatDate(value),
    formatPercent: (value: number) => format.value.formatPercent(value),
  }
}
