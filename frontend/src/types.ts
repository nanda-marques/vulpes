export type Severity = 'info' | 'low' | 'medium' | 'high'
export type RiskLevel = 'low' | 'moderate' | 'high' | 'critical' | 'inconclusive'
export type Mode = 'qr' | 'url' | 'message' | 'image'

export type Finding = {
  code: string
  title: string
  description: string
  severity: Severity
  source: string
}

export type Analysis = {
  analysis_id: string
  content_type: string
  status: string
  risk_level: RiskLevel
  risk_score: number
  summary: string
  explanation: string
  findings: Finding[]
  recommendations: string[]
  disclaimer: string
  metadata: Record<string, unknown>
}

export type HistoryItem = {
  analysis_id: string
  content_type: string
  risk_level: string
  risk_score: number
  summary: string
  created_at: string | null
}
