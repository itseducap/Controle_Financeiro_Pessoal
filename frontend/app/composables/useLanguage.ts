import { portuguese } from '~/utils/translations'

export type Language = 'pt-BR' | 'en-US'

export function useLanguage() {
  const language = useState<Language>('orbit-language', () => 'pt-BR')

  function t(message: string | undefined, values: Record<string, string | number> = {}) {
    if (!message) return ''
    const translated =
      language.value === 'pt-BR' && Object.hasOwn(portuguese, message)
        ? (portuguese[message] ?? message)
        : message
    return translated.replace(/\{(\w+)\}/g, (token, key) => String(values[key] ?? token))
  }

  return { language, t }
}
