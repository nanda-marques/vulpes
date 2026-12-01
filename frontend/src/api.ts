import type { Analysis } from './types'

async function parseResponse(response: Response): Promise<Analysis> {
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.detail || 'Não foi possível realizar a análise.')
  }
  return response.json()
}

export async function analyzeText(kind: 'url' | 'message', value: string) {
  const key = kind === 'url' ? 'url' : 'text'
  const response = await fetch(`/api/v1/analyze/${kind}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ [key]: value })
  })
  return parseResponse(response)
}

export async function analyzeFile(kind: 'qr' | 'image', file: File) {
  const form = new FormData()
  form.append('file', file)
  const response = await fetch(`/api/v1/analyze/${kind}`, { method: 'POST', body: form })
  return parseResponse(response)
}
