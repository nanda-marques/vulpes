# Volupes Sentinel

Plataforma de apoio à identificação e prevenção de possíveis fraudes digitais. O MVP inicial reúne análise de QR Codes, URLs, mensagens e imagens em uma API única, com consolidação explicável de evidências.

> **Aviso:** esta versão é experimental. Um resultado de baixo risco não garante segurança, e um resultado de alto risco não comprova fraude. Não use o sistema como única base para decisões financeiras. Não abra nem pague conteúdos suspeitos.

## Módulos iniciais

- **QR Shield:** decodifica QR Codes de imagens, identifica payloads que parecem URLs ou Pix, exibe o domínio extraído e encaminha URLs para análise estática. Não abre links nem valida beneficiários Pix.
- **Link Shield:** analisa características estáticas de URLs. Não visita o endereço informado.
- **Message Shield:** identifica padrões heurísticos de engenharia social em português.
- **Image Shield:** extrai QR Codes e oferece ponto de extensão para OCR. OCR não está habilitado por padrão.
- **Fraud Intelligence:** consolida evidências sem somar duplicatas como se fossem independentes.

## Stack

- Frontend: React, TypeScript, Vite.
- Backend: Python, FastAPI, Pydantic.
- Persistência inicial: SQLite via SQLAlchemy.
- QR: OpenCV QRCodeDetector.
- Testes: Pytest.
- Execução: Docker Compose opcional.

## Requisitos

- Python 3.11+
- Node.js 20+
- npm
- (Opcional) Docker Desktop

## 1. Executar o backend

No terminal, a partir da raiz do projeto:

```bash
cd backend
python -m venv .venv
```

Ativar o ambiente:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Instalar e iniciar:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API: http://localhost:8000  
Documentação interativa: http://localhost:8000/docs  
Health check: http://localhost:8000/health

## 2. Executar o frontend

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

O Vite encaminha `/api` para `http://localhost:8000`.

## 3. Executar com Docker

Na raiz:

```bash
docker compose up --build
```

Frontend: http://localhost:5173  
API: http://localhost:8000/docs

O compose usa SQLite dentro do container para facilitar o primeiro teste. Para produção, configure PostgreSQL e armazenamento apropriado.

## Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Estado da API |
| POST | `/api/v1/analyze/url` | Analisa uma URL |
| POST | `/api/v1/analyze/message` | Analisa uma mensagem |
| POST | `/api/v1/analyze/qr` | Recebe imagem e decodifica QR |
| POST | `/api/v1/analyze/image` | Analisa imagem e procura QR |
| GET | `/api/v1/analyses` | Lista análises recentes |

Exemplo URL:

```bash
curl -X POST http://localhost:8000/api/v1/analyze/url \
  -H "Content-Type: application/json" \
  -d '{"url":"https://exemplo.com/login"}'
```

Exemplo mensagem:

```bash
curl -X POST http://localhost:8000/api/v1/analyze/message \
  -H "Content-Type: application/json" \
  -d '{"text":"Sua conta será bloqueada. Acesse o link e informe sua senha imediatamente."}'
```

## Estrutura

```text
volupes-sentinel/
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── modules/
│   │   └── schemas/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
├── docs/
├── .env.example
└── docker-compose.yml
```

## QR Shield — comportamento implementado

1. Recebe imagens PNG, JPEG ou WEBP respeitando o limite de upload configurado.
2. Decodifica o QR Code sem abrir o conteúdo extraído.
3. Quando o conteúdo é uma URL HTTP/HTTPS, apresenta o endereço e o domínio e executa as heurísticas do Link Shield.
4. Sinaliza encurtadores, uso de IP, credenciais embutidas, domínios internacionalizados, subdomínios numerosos, portas não usuais, termos sensíveis e ausência de HTTPS.
5. Identifica conteúdos com prefixo compatível com payload EMV/Pix, sem afirmar que o pagamento ou beneficiário foi validado.
6. Exibe indicadores, classificação heurística e recomendações orientadas ao consumidor.

A pontuação de risco é uma heurística experimental baseada na severidade e quantidade de indicadores; não é uma probabilidade nem uma confirmação de fraude.

## Limitações conhecidas do MVP

1. O Link Shield faz análise estática: não segue redirecionamentos nem acessa sites. Isso é intencional para evitar SSRF e execução de conteúdo hostil.
2. A análise de domínio é heurística e não substitui reputação de fontes externas.
3. O Message Shield usa regras demonstrativas; ainda não é um classificador de machine learning.
4. O QR Shield decodifica conteúdo, mas não valida a legitimidade de um pagamento Pix.
5. O Image Shield procura QR Codes. OCR e detecção forense de manipulação são etapas futuras.
6. A pontuação é um indicador interno experimental, não uma probabilidade estatística.
7. Não envie senhas, tokens, documentos pessoais, dados bancários ou informações privadas para testes.

## Próximas etapas recomendadas

Consulte `docs/DEVELOPMENT_GUIDE.md`, `docs/ARCHITECTURE.md` e `docs/SECURITY.md`.

## Contribuição

Use branches por funcionalidade, abra Pull Requests para `develop` e inclua testes para mudanças no backend. Não envie `.env`, dados pessoais ou datasets sem licença compatível.

## Licença

MIT. Consulte `LICENSE`.
