import type { Analysis, HistoryItem } from './types'

const API_BASE = ((import.meta.env.VITE_API_URL as string | undefined) ?? '').replace(/\/+$/, '')

/** Mostra a URL real que está sendo chamada — ajuda a diagnosticar. */
function describeEndpoint(input: string) {
  const origin = API_BASE || (typeof window !== 'undefined' ? window.location.origin : '')
  return `${origin}${input}`
}

async function parse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = await response.json().catch(() => ({} as any))
    let detail: string
    if (typeof body?.detail === 'string') {
      detail = body.detail
    } else if (Array.isArray(body?.detail)) {
      detail = body.detail
        .map((d: any) => `${(d.loc ?? []).join('.')}: ${d.msg ?? 'inválido'}`)
        .join('; ')
    } else {
      detail = `HTTP ${response.status} ${response.statusText}`.trim()
    }

    throw new Error(detail)
  }
  return response.json() as Promise<T>
}

async function request(input: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(`${API_BASE}${input}`, init)
  } catch {
    throw new Error(
      `Falha de rede ao chamar ${describeEndpoint(input)}. ` +
      `Verifique CORS, a variável VITE_API_URL e se o backend está no ar.`
    )
  }
}

export async function analyzeText(kind: 'url' | 'message', value: string): Promise<Analysis> {
  const key = kind === 'url' ? 'url' : 'message'
  return parse<Analysis>(await request(`/api/v1/analyze/${kind}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ [key]: value })
  }))
}

export async function analyzeFile(kind: 'qr' | 'image', file: File): Promise<Analysis> {
  const form = new FormData()
  form.append('file', file)
  return parse<Analysis>(await request(`/api/v1/analyze/${kind}`, { method: 'POST', body: form }))
}

export async function fetchHistory(): Promise<HistoryItem[]> {
  return parse<HistoryItem[]>(await request('/api/v1/analyses?limit=8'))
}