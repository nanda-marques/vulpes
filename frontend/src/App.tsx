import { useState } from 'react'
import { analyzeFile, analyzeText } from './api'
import type { Analysis } from './types'

import logo from './assets/logo.png'

type Mode = 'url' | 'message' | 'qr' | 'image'

const labels: Record<Mode, string> = {
  url: 'Link ou endereço',
  message: 'Mensagem suspeita',
  qr: 'QR Code',
  image: 'Imagem'
}

export default function App() {
  const [mode, setMode] = useState<Mode>('qr')
  const [value, setValue] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [result, setResult] = useState<Analysis | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function submit() {
    setLoading(true); setError(''); setResult(null)
    try {
      const data = mode === 'url' || mode === 'message'
        ? await analyzeText(mode, value)
        : file ? await analyzeFile(mode, file) : null
      if (!data) throw new Error('Selecione um arquivo para analisar.')
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Erro inesperado.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#">
          <img src={logo} alt="Volupes" className="brand-logo" />
          <span>VOLUPES <b>SENTINEL</b></span>
        </a>
        <span className="status"><i /> PROTEÇÃO DIGITAL</span>
      </header>

      <section className="hero">
        <p className="eyebrow">INTELIGÊNCIA CONTRA FRAUDES DIGITAIS</p>
        <h1>Antes de confiar,<br /><em>verifique.</em></h1>
        <p className="lead">Analise QR Codes, links, mensagens e imagens suspeitas em um só lugar.</p>
      </section>

      <section className="workspace">
        <div className="panel">
          <div className="panel-heading">
            <div><span className="eyebrow">CENTRAL DE ANÁLISE</span><h2>O que você deseja verificar?</h2></div>
            <span className="lock">⌑ Análise indicativa</span>
          </div>
          <div className="tabs">
            {(['qr', 'url', 'message', 'image'] as Mode[]).map(item =>
              <button key={item} className={mode === item ? 'tab active' : 'tab'} onClick={() => {setMode(item); setResult(null); setError('')}}>
                {item === 'qr' ? '▦' : item === 'url' ? '↗' : item === 'message' ? '☷' : '▧'} {labels[item]}
              </button>
            )}
          </div>
          {(mode === 'url' || mode === 'message') ? (
            <textarea value={value} onChange={e => setValue(e.target.value)} placeholder={mode === 'url' ? 'Cole aqui o link que deseja verificar...' : 'Cole aqui a mensagem recebida...'} />
          ) : (
            <label className="dropzone">
              <input type="file" accept="image/png,image/jpeg,image/webp" onChange={e => setFile(e.target.files?.[0] || null)} />
              <span className="upload-icon">↑</span>
              <strong>{file ? file.name : `Selecione uma ${mode === 'qr' ? 'imagem com QR Code' : 'imagem'} para análise`}</strong>
              <small>PNG, JPG ou WEBP · até 5 MB</small>
            </label>
          )}
          <button className="analyze" onClick={submit} disabled={loading || ((mode === 'url' || mode === 'message') ? !value.trim() : !file)}>
            {loading ? 'Analisando...' : 'Analisar conteúdo  →'}
          </button>
          <p className="privacy">Seus conteúdos são processados para análise. Esta versão não deve receber informações sensíveis.</p>
          {error && <div className="error">{error}</div>}
        </div>

        {result && <section className="result">
          <div className="result-top">
            <div><span className="eyebrow">RESULTADO DA ANÁLISE</span><h2>{result.risk_level === 'high' ? 'Alto risco' : result.risk_level === 'attention' ? 'Atenção' : result.risk_level === 'low' ? 'Baixo risco aparente' : 'Análise inconclusiva'}</h2></div>
            <div className={`score ${result.risk_level}`}>{result.risk_score}<small>/100</small></div>
          </div>
          <p>{result.summary}</p>
          <h3>Indicadores encontrados</h3>
          {result.findings.map(f => <article className="finding" key={f.code}><b>{f.title}</b><p>{f.description}</p><small>{f.source} · {f.severity}</small></article>)}
          <h3>Recomendações</h3>
          <ul>{result.recommendations.map(item => <li key={item}>{item}</li>)}</ul>
          {typeof result.metadata.decoded_content === 'string' && result.metadata.decoded_content && <p className="decoded"><b>Conteúdo decodificado:</b> {result.metadata.decoded_content}</p>}
          <small className="disclaimer">{result.disclaimer}</small>
        </section>}
      </section>

      <section className="modules">
        <div><span>01</span><b>QR Shield</b><small>Leitura e análise de QR Codes</small></div>
        <div><span>02</span><b>Link Shield</b><small>Inspeção estática de endereços</small></div>
        <div><span>03</span><b>Message Shield</b><small>Sinais de engenharia social</small></div>
        <div><span>04</span><b>Image Shield</b><small>Leitura inicial de imagens</small></div>
      </section>
      <footer>VOLUPES SENTINEL <span>·</span> MVP EXPERIMENTAL · NÃO É GARANTIA DE SEGURANÇA</footer>
    </main>
  )
}
