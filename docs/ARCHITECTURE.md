# Arquitetura

## Princípios

- Monólito modular no MVP.
- Cada detector é independente e retorna evidências padronizadas.
- Fraud Intelligence consolida evidências, não substitui os detectores.
- Análise estática de URLs por padrão: nenhum acesso automático ao destino.
- Dados mínimos e sem retenção de conteúdo original por padrão.

## Componentes

- Frontend React: captura entrada e apresenta resultado.
- API FastAPI: valida requisições e encaminha ao módulo correto.
- QR Shield: decodificação OpenCV.
- Link Shield: parsing e heurísticas estáticas.
- Message Shield: regras iniciais substituíveis por modelos.
- Image Shield: busca QR; OCR é extensão futura.
- Fraud Intelligence: consolidação, explicações e recomendações.
- Persistência: guarda metadados do resultado, sem payload original.

## Fluxo

1. Cliente envia texto ou arquivo.
2. API valida formato e tamanho.
3. Detector específico extrai evidências.
4. Motor consolida achados e define resultado indicativo.
5. API persiste metadados mínimos.
6. Cliente recebe resultado e recomendações.

## Evolução

Quando necessário, mover processamento pesado (OCR, modelos de áudio e visão) para workers assíncronos. Não adotar microsserviços antes de haver necessidade operacional.
