import type { HealthResponse, TradeBreak, TriageResult } from './types'

const API_BASE = import.meta.env.VITE_API_BASE ?? '/api'

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request<T>(method: 'GET' | 'POST', path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    method,
    headers: { Accept: 'application/json', ...init?.headers },
  })
  if (!response.ok) {
    throw new ApiError(response.status, `${method} ${path} failed: ${response.status}`)
  }
  return (await response.json()) as T
}

export const getHealth = (init?: RequestInit) => request<HealthResponse>('GET', '/health', init)

export const listBreaks = (init?: RequestInit) => request<TradeBreak[]>('GET', '/breaks', init)

export const triageBreak = (breakId: string, init?: RequestInit) =>
  request<TriageResult>('POST', `/breaks/${encodeURIComponent(breakId)}/triage`, init)
