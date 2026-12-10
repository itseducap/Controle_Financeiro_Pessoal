type ApiFailure = {
  code: string
  message: string
  fields?: Record<string, string>
}

export class ApiError extends Error {
  constructor(
    public status: number,
    public details: ApiFailure,
  ) {
    super(details.message)
  }
}

export function apiMessage(error: unknown, fallback: string) {
  return error instanceof ApiError ? error.message : fallback
}

export function createApiClient() {
  let csrf: string | undefined

  async function request<T>(path: string, method = 'GET', body?: unknown, token?: string) {
    const headers = new Headers({ Accept: 'application/json' })
    if (body !== undefined) headers.set('Content-Type', 'application/json')
    if (token) headers.set('X-CSRFToken', token)
    const response = await fetch(path, {
      method,
      headers,
      credentials: 'same-origin',
      body: body === undefined ? undefined : JSON.stringify(body),
    })
    if (response.status === 204) return undefined as T
    const data = await response.json().catch(() => null)
    if (!response.ok || data === null) {
      throw new ApiError(
        response.status,
        typeof data?.error?.message === 'string'
          ? data.error
          : { code: 'unavailable', message: 'Unable to reach Orbit. Try again.' },
      )
    }
    return data as T
  }

  async function refreshCsrf() {
    csrf = undefined
    const data = await request<{ csrfToken: string }>('/api/auth/csrf/')
    csrf = data.csrfToken
  }

  return {
    request,
    refreshCsrf,
    clearCsrf() {
      csrf = undefined
    },
    async write<T>(path: string, method: 'POST' | 'PUT', body?: unknown) {
      if (!csrf) await refreshCsrf()
      try {
        return await request<T>(path, method, body, csrf)
      } catch (error) {
        if (error instanceof ApiError && error.details.code === 'csrf_failed') csrf = undefined
        throw error
      }
    },
  }
}
