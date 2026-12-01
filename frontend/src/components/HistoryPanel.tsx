import type { HistoryItem } from '../types'
import { LEVEL_LABEL, TYPE_LABEL } from './labels'

type Props = { items: HistoryItem[]; loading: boolean; error: string; onRetry: () => void }

function when(value: string | null): string {
  if (!value) return ''
  const date = new Date(value.endsWith('Z') || value.includes('+') ? value : `${value}Z`)
  return Number.isNaN(date.getTime()) ? '' : date.toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
}

export default function HistoryPanel({ items, loading, error, onRetry }: Props) {
  return (
    <section className="history">
      <div className="section-head">
        <div><span className="eyebrow">HISTÓRICO</span><h2>Análises recentes</h2></div>
        <button className="ghost" onClick={onRetry} disabled={loading}>Atualizar</button>
      </div>
      {loading && items.length === 0 && <p className="muted">Carregando histórico…</p>}
      {error && <div className="error" role="alert">{error}</div>}
      {!loading && !error && items.length === 0 && (
        <p className="muted">Nenhuma análise realizada ainda. Seu histórico aparecerá aqui (sem o conteúdo analisado).</p>
      )}
      <ul className="history-list">
        {items.map(item => (
          <li key={item.analysis_id}>
            <span className={`dot lvl-${item.risk_level}`} />
            <div>
              <b>{TYPE_LABEL[item.content_type] ?? item.content_type}</b>
              <small>{when(item.created_at)}</small>
            </div>
            <span className={`badge lvl-${item.risk_level}`}>
              {LEVEL_LABEL[item.risk_level] ?? 'Atenção'}{item.risk_level !== 'inconclusive' ? ` · ${item.risk_score}` : ''}
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}
