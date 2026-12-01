# Guia passo a passo de desenvolvimento

Este guia descreve a evolução do scaffold até um MVP testável. Faça uma etapa por vez; não implemente todos os módulos simultaneamente.

## Etapa 0 — Preparar o ambiente

1. Instale Python 3.11 ou superior.
2. Instale Node.js 20 ou superior.
3. Instale Git.
4. Extraia o ZIP.
5. Abra a pasta `volupes-sentinel` no VS Code.
6. Siga as instruções do README para iniciar backend e frontend.
7. Acesse `/docs` e teste a API.

Se `opencv-python-headless` não instalar no seu sistema, confira a versão do Python e a compatibilidade do pacote.

## Etapa 1 — Criar o repositório remoto

1. No GitHub, crie um repositório chamado `volupes-sentinel`.
2. Não gere README, licença ou `.gitignore` no GitHub, pois já existem localmente.
3. No terminal, dentro da pasta raiz:

```bash
git init
git add .
git commit -m "chore: create Volupes Sentinel MVP scaffold"
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/volupes-sentinel.git
git push -u origin main
```

Substitua `SEU-USUARIO` pelo usuário ou organização da equipe.

## Etapa 2 — Validar o funcionamento inicial

Backend:

```bash
cd backend
python -m venv .venv
```

Ative o ambiente e execute:

```bash
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload
```

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

Teste primeiro mensagens e URLs. Depois teste o QR com uma imagem de QR Code criada pela própria equipe contendo uma URL fictícia de teste.

## Etapa 3 — Fortalecer QR Shield

1. Criar testes para QR válido, imagem inválida e QR vazio.
2. Diferenciar URL, texto, payload Pix EMV e outros formatos.
3. Implementar parser EMV Pix que valide estrutura e CRC, com testes.
4. Exibir campos decodificados com cuidado, sem afirmar que o pagamento é legítimo.
5. Testar QR com baixa resolução, rotação e iluminação ruim.
6. Nunca abrir automaticamente a URL decodificada.

## Etapa 4 — Fortalecer Link Shield

1. Criar testes para URLs inválidas, IP literal, punycode, subdomínios e userinfo.
2. Implementar extração correta do domínio registrável usando uma Public Suffix List atualizada.
3. Integrar reputação de fontes externas por adaptadores independentes.
4. Respeitar limites, termos de uso e chaves de API.
5. Não buscar URLs fornecidas diretamente a partir do servidor sem um serviço isolado e controles contra SSRF.
6. Se futuramente houver expansão de redirecionamentos, utilizar ambiente isolado, bloqueio de redes privadas e validação de cada salto.

## Etapa 5 — Evoluir Message Shield para ML

1. Criar dataset versionado com origem, licença e rótulo.
2. Incluir mensagens legítimas e fraudulentas em português brasileiro.
3. Remover dados pessoais e segredos.
4. Separar treino, validação e teste por campanha ou origem, evitando vazamento.
5. Criar baseline TF-IDF + Logistic Regression.
6. Medir precision, recall, F1 e false positive rate.
7. Comparar com Transformer apenas se houver dados e recursos suficientes.
8. Versionar modelo, dataset e métricas.

Não use dados de conversas privadas sem base legal, autorização e anonimização apropriada.

## Etapa 6 — Evoluir Image Shield

1. Integrar OCR em um worker isolado.
2. Extrair texto, datas e valores sem declarar autenticidade.
3. Implementar verificações de consistência e apresentar evidências.
4. Adicionar limites de resolução, tamanho e tempo de processamento.
5. Considerar detecção de manipulação apenas após obter dataset confiável e avaliação.

## Etapa 7 — Desenvolver Fraud Intelligence

1. Definir um esquema padronizado de evidência.
2. Registrar fonte, horário, versão do detector e confiança.
3. Deduplicar evidências correlacionadas.
4. Separar severidade, confiança e risco consolidado.
5. Adicionar estado `inconclusive`.
6. Explicar quais evidências alteraram a avaliação.
7. Testar casos em que os módulos discordam.

A pontuação atual é uma regra de demonstração. Calibre pesos e limites com dados rotulados e avaliação independente antes de qualquer uso público.

## Etapa 8 — Segurança e privacidade

Antes de disponibilizar para usuários:

- Validar conteúdo real dos arquivos, não apenas extensão ou MIME declarado.
- Limitar tamanho, dimensões e tempo de processamento.
- Processar uploads em diretório temporário isolado e apagá-los.
- Não registrar texto integral de mensagens ou conteúdo de imagens.
- Aplicar rate limiting.
- Configurar limites de requisição e proteção contra abuso.
- Configurar HTTPS e segredos por variáveis de ambiente.
- Avaliar LGPD, política de privacidade e retenção.
- Revisar CORS e autenticação se houver histórico individual.
- Fazer revisão de segurança independente.

## Etapa 9 — Testes e validação

Monte um conjunto de avaliação com:
- QR Codes benignos e suspeitos.
- URLs legítimas e de phishing.
- Mensagens legítimas e fraudulentas.
- Imagens com texto e QR Code.
- Exemplos ambíguos e dados incompletos.

Registre resultados e erros por modalidade. Não use apenas acurácia: reporte precision, recall, F1, taxa de falsos positivos, latência e limitações.

## Etapa 10 — Deploy

Para uma demonstração:
1. Publique o frontend em um serviço estático.
2. Publique a API em um serviço compatível com Docker.
3. Configure CORS apenas para o domínio publicado.
4. Configure banco persistente.
5. Não coloque chaves de API no frontend.
6. Configure HTTPS.
7. Execute testes de fumaça após publicação.

O SQLite do scaffold é adequado para desenvolvimento local. Para uma implantação multiusuário, migre para PostgreSQL e use migrações de schema (por exemplo, Alembic).

## Definição de pronto

Uma funcionalidade só está pronta quando:
- tem comportamento documentado;
- tem testes automatizados;
- trata entradas inválidas;
- explica suas limitações;
- não expõe dados pessoais;
- está integrada à interface;
- foi revisada por outro integrante.
