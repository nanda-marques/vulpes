# Volupes Sentinel — MVP

Plataforma de apoio à identificação e prevenção de possíveis fraudes digitais. Permite analisar QR Codes, links, mensagens e imagens **antes** de clicar, pagar ou responder.

> **Aviso:** a pontuação é **indicativa** (regras heurísticas), não é probabilidade estatística e não comprova fraude. Um resultado baixo não garante segurança.

## Módulos

| Módulo | O que faz |
|---|---|
| **QR Shield** | Decodifica QR Codes (OpenCV), identifica URL / possível Pix / texto. URLs vão ao Link Shield; textos ao Message Shield. Não abre links nem valida beneficiário Pix. |
| **Link Shield** | Análise estática: sem HTTPS, IP no lugar de domínio, encurtadores, credenciais na URL, domínio internacionalizado (punycode), subdomínios excessivos, portas incomuns, termos sensíveis (login, senha, pagamento, segurança…). Nunca acessa a URL nem segue redirecionamentos. |
| **Message Shield** | Heurísticas: urgência, ameaças, pedido de senha/códigos, Pix/transferência, falsos representantes, prêmios/ganhos, manipulação emocional. Links na mensagem são analisados estaticamente. Sem Machine Learning. |
| **Image Shield** | Upload PNG/JPEG/WEBP, procura QR Codes e encaminha o conteúdo. Mensagem clara quando não há QR Code. Sem OCR nem detecção de deepfake. |
| **Fraud Intelligence** | Consolida os achados: cada indicador é contado uma única vez; classifica em baixo / moderado / alto / crítico (ou inconclusivo), com explicação e recomendações. |

Pontuação: baixo 0–19 · moderado 20–44 · alto 45–69 · crítico 70–100 (pesos por indicador: baixo 8, médio 18, alto 35).

## Requisitos

Python 3.11+ · Node.js 20+ · npm · (opcional) Docker Desktop

## Instalação e execução no Windows (PowerShell)

Abra **dois** terminais PowerShell na raiz do projeto.

**Terminal 1 — Backend**
```powershell
cd backend
python -m venv .venv
# Se a ativação for bloqueada: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — Frontend**
```powershell
cd frontend
npm install
npm run dev
```

| Serviço | URL |
|---|---|
| Interface | http://localhost:5173 |
| API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |
| Health | http://localhost:8000/health |

O frontend usa um proxy do Vite (`/api` → `http://localhost:8000`); para outro destino defina `VITE_API_PROXY_TARGET`.

### macOS / Linux
```bash
cd backend && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && cp .env.example .env && uvicorn app.main:app --reload
# em outro terminal
cd frontend && npm install && npm run dev
```

### Docker Compose
```powershell
docker compose up --build
```
Interface em http://localhost:5173 e API em http://localhost:8000. O banco SQLite fica no volume `sentinel_data`.

## Publicação: backend no Render + frontend na Vercel

**1. Backend (Render)** — o repositório já tem `render.yaml` (Blueprint) e o `backend/Dockerfile` lê `$PORT`.
1. Suba o projeto para um repositório no GitHub.
2. No Render: *New → Blueprint* e selecione o repositório (ou *New → Web Service*, runtime Docker, Root Directory `backend`).
3. Em *Environment*, defina `CORS_ORIGINS` = URL do frontend na Vercel (ex.: `https://volupes-sentinel.vercel.app`, sem barra final).
4. Após o deploy, teste `https://SEU-API.onrender.com/health` e `/docs`.

**2. Frontend (Vercel)**
1. *Add New Project* → importe o repositório e defina **Root Directory = `frontend`** (preset Vite é detectado; há `vercel.json`).
2. Em *Environment Variables* crie `VITE_API_URL` = URL do Render (ex.: `https://volupes-sentinel-api.onrender.com`, sem barra final) **antes** do deploy — a variável é embutida no build; se mudar, faça redeploy.
3. Se a URL final da Vercel for diferente da que pôs em `CORS_ORIGINS`, atualize no Render. Previews `*.vercel.app` já são aceitos por `CORS_ORIGIN_REGEX`.

Observações: no plano gratuito do Render o serviço "dorme" após inatividade (a primeira requisição demora) e o disco é efêmero — o histórico em SQLite é perdido a cada deploy/reinício. Para persistência real, use um disco persistente (plano pago, montado em `/app/data`) ou um Postgres (`DATABASE_URL`, adicionando `psycopg2-binary` ao `requirements.txt`). Não foi possível testar o deploy neste ambiente.

## Testes e build

```powershell
cd backend
pytest              # testes de detectores, serviços e API
cd ..\frontend
npm run build       # tsc + vite build
```

## API

| Método | Rota | Entrada |
|---|---|---|
| GET | `/health` | — |
| POST | `/api/v1/analyze/url` | JSON `{"url": "..."}` |
| POST | `/api/v1/analyze/message` | JSON `{"text": "..."}` |
| POST | `/api/v1/analyze/qr` | multipart `file` (PNG/JPEG/WEBP) |
| POST | `/api/v1/analyze/image` | multipart `file` (PNG/JPEG/WEBP) |
| GET | `/api/v1/analyses?limit=20` | histórico (máx. 100) |

Resposta padronizada: `analysis_id`, `content_type`, `risk_level` (`low|moderate|high|critical|inconclusive`), `risk_score` (0–100), `summary`, `explanation`, `findings[]`, `recommendations[]`, `disclaimer`, `metadata`. Erros: `{"detail": "mensagem"}` (400 vazio, 413 excede limite, 415 formato, 422 entrada/imagem inválida, 500 erro interno).

## Configuração (`.env`)

`DATABASE_URL`, `CORS_ORIGINS` (lista separada por vírgulas), `MAX_UPLOAD_MB` (padrão 5), `APP_ENV`. Veja `.env.example`.

## Privacidade e segurança

- Nenhuma URL é acessada; nenhum conteúdo é executado; nenhuma integração externa.
- O banco guarda apenas metadados (tipo, nível, pontuação, resumo genérico, data) — **não** o texto, URL, imagem ou conteúdo decodificado. O conteúdo decodificado só aparece na resposta da própria requisição.
- Imagens são validadas pela assinatura real do arquivo (não só pelo Content-Type) e limitadas por `MAX_UPLOAD_MB`.

## Escolhas técnicas

- Rotas finas; a orquestração fica em `backend/app/services/analysis_service.py`, que é testável sem FastAPI.
- Cobertura do QR com variações simples da imagem (borda, binarização, escala, composição de transparência) para aumentar a taxa de leitura.
- O protótipo legado em Streamlit (`app.py`, que dependia de um diretório `src/` ausente) foi removido; a plataforma é React + FastAPI.

## Limitações conhecidas

- Heurísticas por regras: geram falsos positivos e falsos negativos; não há reputação de domínio, blocklists nem consulta DNS (de propósito, para não acessar nada).
- O detector `QRCodeDetector` do OpenCV pode falhar com QR Codes borrados, pequenos, em ângulo ou múltiplos na mesma imagem (apenas o primeiro é lido).
- Pix: apenas identifica o formato (prefixo `000201`); não decodifica nem valida campos, valor ou beneficiário.
- Sem OCR, deepfake, autenticação ou pagamentos (fora do escopo do MVP).
- O histórico é global (sem usuários) e não é apagado automaticamente.
- O frontend em Docker executa o servidor de desenvolvimento do Vite (suficiente para MVP/local).
- Validação nesta entrega: ver `CHANGELOG.md`.

Documentação adicional em `docs/`.
