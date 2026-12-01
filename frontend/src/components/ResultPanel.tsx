import type { Analysis } from '../types'
import { LEVEL_LABEL, PAYLOAD_LABEL, SEVERITY_LABEL, SOURCE_LABEL, TYPE_LABEL } from './labels'

function str(value: unknown): string | null {
  return typeof value === 'string' && value ? value : null
}

export default function ResultPanel({ result }: { result: Analysis }) {
  const level = result.risk_level
  const inconclusive = level === 'inconclusive'
  const payload = str(result.metadata.qr_payload_type)
  const decoded = str(result.metadata.decoded_content)
  const host = str(result.metadata.destination_host) ?? str(result.metadata.host)
  const evidence = result.findings.filter(f => f.severity !== 'info')
  const notes = result.findings.filter(f => f.severity === 'info')

  return (
    <section className="result" aria-live="polite">
      <div className="result-top">
        <div>
          <span className="eyebrow">{TYPE_LABEL[result.content_type] ?? result.content_type} · RESULTADO</span>
          <h2>{LEVEL_LABEL[level] ?? 'Resultado'}</h2>
        </div>
        <span className={`badge lvl-${level}`}>{LEVEL_LABEL[level] ?? level}</span>
      </div>

      {!inconclusive && (
        <div className={`meter lvl-${level}`} role="img" aria-label={`Pontuação indicativa ${result.risk_score} de 100`}>
          <div className="meter-bar"><i style={{ width: `${Math.max(result.risk_score, 3)}%` }} /></div>
          <div className="meter-scale"><span>Baixo</span><span>Moderado</span><span>Alto</span><span>Crítico</span></div>
          <p className="meter-score"><b>{result.risk_score}</b>/100 · pontuação indicativa, não é probabilidade de fraude</p>
        </div>
      )}

      <p className="summary">{result.summary}</p>
      {result.explanation && <p className="explanation">{result.explanation}</p>}

      {(payload || decoded || host) && (
        <div className="details">
          {payload && <div><small>TIPO DE CONTEÚDO</small><b>{PAYLOAD_LABEL[payload] ?? payload}</b></div>}
          {host && <div><small>DOMÍNIO IDENTIFICADO</small><b>{host}</b></div>}
          {decoded && <div className="wide"><small>CONTEÚDO IDENTIFICADO (NÃO ABERTO)</small><code>{decoded}</code></div>}
        </div>
      )}

      <h3>Indicadores encontrados {evidence.length > 0 && <span className="count">{evidence.length}</span>}</h3>
      {evidence.length === 0 && <p className="muted">Nenhum indicador de risco foi identificado.</p>}
      {evidence.map(f => (
        <article className={`finding sev-${f.severity}`} key={f.code}>
          <div className="finding-head"><b>{f.title}</b><span className="sev">{SEVERITY_LABEL[f.severity]}</span></div>
          <p>{f.description}</p>
          <small>{SOURCE_LABEL[f.source] ?? f.source}</small>
        </article>
      ))}
      {notes.length > 0 && (
        <ul className="notes">{notes.map(f => <li key={f.code}><b>{f.title}.</b> {f.description}</li>)}</ul>
      )}

      <h3>Recomendações</h3>
      <ul className="recs">{result.recommendations.map(r => <li key={r}>{r}</li>)}</ul>
      <small className="disclaimer">{result.disclaimer}</small>
    </section>
  )
}
