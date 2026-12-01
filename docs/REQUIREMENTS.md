# Requisitos do MVP

## Requisitos funcionais

- RF01: receber URL e apresentar análise estática.
- RF02: receber mensagem e identificar padrões conhecidos de engenharia social.
- RF03: receber imagem e decodificar QR Code.
- RF04: classificar tipo de conteúdo extraído do QR.
- RF05: analisar imagem e identificar QR Code quando presente.
- RF06: consolidar evidências em resultado explicável.
- RF07: apresentar recomendações preventivas.
- RF08: listar metadados de análises recentes no backend.

## Requisitos não funcionais

- RNF01: interface responsiva.
- RNF02: API documentada via OpenAPI.
- RNF03: testes automatizados.
- RNF04: limites de tamanho e tipo de upload.
- RNF05: não acessar automaticamente URLs fornecidas.
- RNF06: minimizar armazenamento de conteúdo pessoal.
- RNF07: separar severidade, confiança e pontuação de risco.
- RNF08: apresentar limitações e estado inconclusivo.

## Fora do escopo inicial

- Autenticação e contas pessoais.
- Confirmação de transações Pix.
- Acesso direto a contas bancárias.
- Bloqueio automático de sites.
- Detector confiável de deepfake de áudio.
- Verificação definitiva de autenticidade de comprovantes.
- Extensão de navegador ou aplicativo nativo.
