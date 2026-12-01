export type Finding = {
  code: string
  title: string
  description: string
  severity: 'info' | 'low' | 'medium' | 'high'
  source: string
}

export type Analysis = {
  analysis_id: string
  content_type: string
  status: string
  risk_level: 'low' | 'attention' | 'high' | 'inconclusive'
  risk_score: number
  summary: string
  findings: Finding[]
  recommendations: string[]
  disclaimer: string
  metadata: Record<string, unknown>
}
