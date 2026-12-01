import { useCallback, useEffect, useRef, useState } from 'react'
import type { DragEvent } from 'react'
import { analyzeFile, analyzeText, fetchHistory } from './api'
import type { Analysis, HistoryItem, Mode } from './types'
import { MODULES } from './components/labels'
import ResultPanel from './components/ResultPanel'
import HistoryPanel from './components/HistoryPanel'
import logo from './assets/logo.png'

const MAX_MB = 5
const IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/webp']
const PLACEHOLDER: Record<'url' | 'message', string> = {
  url: 'Cole aqui o link que deseja verificar, por exemplo: http://exemplo.com/login',
  message: 'Cole aqui a mensagem recebida (SMS, WhatsApp, e-mail...)'
}

export default function App() {
  const [mode, setMode] = useState<Mode>('qr')
  const [text, setText] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [preview, setPreview] = useState('')
  const [dragging, setDragging] = useState(false)
  const [result, setResult] = useState<Analysis | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [historyLoading, setHistoryLoading] = useState(true)
  const [historyError, setHistoryError] = useState('')
  const workspace = useRef<HTMLElement | null>(null)

  const isText = mode === 'url' || mode === 'message'

  const loadHistory = useCallback(async () => {
    setHistoryLoading(true); setHistoryError('')
    try { setHistory(await fetchHistory()) }
    catch (err) { setHistoryError(err instanceof Error ? err.message : 'Erro ao carregar o histórico.') }
    finally { setHistoryLoading(false) }
  }, [])

  useEffect(() => { void loadHistory() }, [loadHistory])

  useEffect(() => {
    if (!file) { setPreview(''); return }
    const url = URL.createObjectURL(file)
    setPreview(url)
    return () => URL.revokeObjectURL(url)
  }, [file])

  function selectMode(next: Mode) {
    setMode(next); setResult(null); setError(''); setText(''); setFile(null)
    workspace.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  function pickFile(candidate: File | null | undefined) {
    setError(''); setResult(null)
    if (!candidate) return
    if (!IMAGE_TYPES.includes(candidate.type)) { setError('Formato não permitido. Envie uma imagem PNG, JPEG ou WEBP.'); return }
    if (candidate.size > MAX_MB * 1024 * 1024) { setError(`O arquivo excede o limite de ${MAX_MB} MB.`); return }
    setFile(candidate)
  }

  function onDrop(event: DragEvent<HTMLLabelElement>) {
    event.preventDefault(); setDragging(false)
    pickFile(event.dataTransfer.files[0])
  }

  async function submit() {
    setLoading(true); setError(''); setResult(null)
    try {
      let data: Analysis
      if (mode === 'url' || mode === 'message') data = await analyzeText(mode, text.trim())
      else if (file) data = await analyzeFile(mode, file)
      else throw new Error('Selecione uma imagem para analisar.')
      setResult(data)
      void loadHistory()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erro inesperado.')
    } finally {
      setLoading(false)
    }
  }

  const total = history.length
  const risky = history.filter(h => h.risk_level === 'high' || h.risk_level === 'critical').length
  const active = MODULES.find(m => m.mode === mode)!

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#">
          <img src={logo} alt="Volupes" className="brand-logo" />
          <span>VOLUPES <b>SENTINEL</b></span>
        </a>
        <span className="status"><i /> ANÁLISE ESTÁTICA · NENHUM LINK É ABERTO</span>
      </header>

      <section className="hero">
        <p className="eyebrow">PREVENÇÃO DE FRAUDES DIGITAIS</p>
        <h1>Antes de confiar, <em>verifique.</em></h1>
        <p className="lead">Analise QR Codes, links, mensagens e imagens suspeitas antes de clicar, pagar ou responder. Tudo é inspecionado de forma estática: nada é acessado ou executado.</p>
        <div className="stats">
          <div><b>{total}</b><small>análises recentes</small></div>
          <div><b>{risky}</b><small>com risco alto ou crítico</small></div>
          <div><b>4</b><small>módulos ativos</small></div>
        </div>
      </section>

      <section className="modules" aria-label="Módulos de análise">
        {MODULES.map((m, i) => (
          <button key={m.mode} className={`module${mode === m.mode ? ' active' : ''}`} onClick={() => selectMode(m.mode)} aria-pressed={mode === m.mode}>
            <span className="module-icon">{m.icon}</span>
            <span className="module-num">0{i + 1}</span>
            <b>{m.name}</b>
            <small>{m.desc}</small>
          </button>
        ))}
      </section>

      <section className="workspace" ref={workspace}>
        <div className="panel">
          <div className="panel-heading">
            <div><span className="eyebrow">{active.name.toUpperCase()}</span><h2>{isText ? (mode === 'url' ? 'Verificar um link' : 'Verificar uma mensagem') : (mode === 'qr' ? 'Verificar um QR Code' : 'Verificar uma imagem')}</h2></div>
            <span className="lock">Análise indicativa</span>
          </div>

          {isText ? (
            <>
              <label className="sr-only" htmlFor="input">{active.tag}</label>
              <textarea id="input" value={text} maxLength={mode === 'url' ? 2048 : 10000} onChange={e => setText(e.target.value)} placeholder={PLACEHOLDER[mode as 'url' | 'message']} />
            </>
          ) : (
            <label className={`dropzone${dragging ? ' drag' : ''}`} onDragOver={e => { e.preventDefault(); setDragging(true) }} onDragLeave={() => setDragging(false)} onDrop={onDrop}>
              <input type="file" accept="image/png,image/jpeg,image/webp" onChange={e => pickFile(e.target.files?.[0])} />
              {preview ? <img src={preview} alt="Pré-visualização" className="preview" /> : <span className="upload-icon">↑</span>}
              <strong>{file ? file.name : mode === 'qr' ? 'Selecione ou arraste uma imagem com QR Code' : 'Selecione ou arraste uma imagem'}</strong>
              <small>PNG, JPEG ou WEBP · até {MAX_MB} MB</small>
            </label>
          )}

          <button className="analyze" onClick={submit} disabled={loading || (isText ? text.trim().length < (mode === 'url' ? 4 : 3) : !file)}>
            {loading ? <><span className="spinner" /> Analisando…</> : 'Analisar conteúdo →'}
          </button>
          <p className="privacy">Links não são abertos e o conteúdo analisado não é armazenado. Não envie dados bancários ou códigos de autenticação.</p>
          {error && <div className="error" role="alert">{error}</div>}
        </div>

        <div className="result-col">
          {loading && <div className="result skeleton" aria-busy="true"><i /><i /><i /><p className="muted">Analisando indicadores…</p></div>}
          {!loading && result && <ResultPanel result={result} />}
          {!loading && !result && (
            <div className="result empty">
              <span className="empty-icon">◈</span>
              <b>Nenhum resultado ainda</b>
              <p className="muted">Envie um conteúdo para análise. O resultado mostrará a classificação, os indicadores e as recomendações.</p>
            </div>
          )}
        </div>
      </section>

      <HistoryPanel items={history} loading={historyLoading} error={historyError} onRetry={() => void loadHistory()} />

      <footer>VOLUPES SENTINEL <span>·</span> MVP · RESULTADOS INDICATIVOS, NÃO SÃO GARANTIA DE SEGURANÇA</footer>
    </main>
  )
}
