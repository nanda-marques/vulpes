import type { Analysis, HistoryItem } from './types'

// Em produção (Vercel) defina VITE_API_URL, ex.: https://volupes-sentinel-api.onrender.com
// Em desenvolvimento fica vazio e o proxy do Vite é usado.
const API_BASE = ((import.meta.env.VITE_API_URL as string | undefined) ?? '').replace(/\/+$/, '')

async function parse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    const detail = typeof body.detail === 'string' ? body.detail : 'Não foi possível concluir a solicitação.'
    throw new Error(detail)
  }
  return response.json() as Promise<T>
}

async function request(input: string, init?: RequestInit): Promise<Response> {
  try {
    return await fetch(`${API_BASE}${input}`, init)
  } catch {
    throw new Error('Não foi possível conectar à API. Verifique se o backend está em execução.')
  }
}

export async function analyzeText(kind: 'url' | 'message', value: string): Promise<Analysis> {
  const key = kind === 'url' ? 'url' : 'text'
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
