# Alterações do MVP

## Backend
- **Corrigido:** `/analyze/image` quebrava (desempacotava 3 valores como 2). Image Shield reescrito.
- Fraud Intelligence: níveis `low/moderate/high/critical/inconclusive`, deduplicação por indicador, `explanation`, recomendações por indicador.
- Link Shield: URLs sem esquema (`www.site.com`), termos no host, mais termos sensíveis (segurança, senha, conta…).
- Message Shield: sem acentos/caixa, novas categorias (ameaças, falso representante, manipulação emocional) e análise estática de links da mensagem.
- QR Shield: transparência, variações de decodificação, textos encaminhados ao Message Shield, esquemas perigosos.
- API: validação por assinatura do arquivo, 400/413/415/422, erros padronizados `{"detail": str}`, CORS (localhost e 127.0.0.1), histórico com limite, falha ao salvar histórico não derruba a análise.
- Testes: 31 testes (analisadores, serviços, consolidação) + testes de API (`tests/test_api.py`).

## Frontend
- Novo dashboard com 4 módulos clicáveis, formulários conectados à API, resultado com medidor de risco, indicadores, recomendações, histórico recente, estados de carregamento/erro/vazio, responsivo. Logo preservada.
- `build` usa `tsc --noEmit` (removido `tsbuildinfo`).

## Infra
- Docker Compose: o frontend agora aponta o proxy para `http://backend:8000` (antes usava localhost e falhava no container).
- Removidos `app.py`, `requirements.txt` e `pytest.ini` da raiz (protótipo Streamlit quebrado).

## Validação realizada (ambiente sem acesso à rede)
- ✅ `pytest` (backend): 31 testes passaram — URL, mensagem, QR (PNG/JPEG/WEBP), imagem sem QR, upload inválido, consolidação.
- ⚠️ `tests/test_api.py` (FastAPI TestClient) **não pôde ser executado** aqui (FastAPI/SQLAlchemy/httpx indisponíveis e sem instalação). Rode `pytest` após `pip install -r requirements.txt`; ele é executado automaticamente.
- ⚠️ `npm run build` e a interface **não puderam ser executados/visualizados** (sem `node_modules`). O TypeScript foi verificado com `tsc` contra stubs de tipos do React; os únicos avisos restantes vinham dos stubs. Rode `npm install && npm run build`.
- ⚠️ `docker compose` não validado.
