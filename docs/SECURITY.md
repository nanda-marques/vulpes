# Segurança e privacidade

Este repositório é um protótipo educacional e não está pronto para processar dados sensíveis em produção.

## Regras obrigatórias

- Não enviar senhas, tokens, documentos, dados bancários ou conteúdo privado para demonstrações.
- Não abrir URLs fornecidas por usuários no backend.
- Não seguir redirecionamentos automaticamente.
- Não executar arquivos enviados.
- Validar tamanho, tipo real e conteúdo de uploads.
- Processar arquivos em ambiente isolado e removê-los após análise.
- Não incluir conteúdo enviado nos logs.
- Armazenar somente metadados necessários.
- Revisar licenças e políticas de APIs externas.
- Definir base legal, finalidade, retenção e direitos dos titulares conforme LGPD.

## Limitações

- A pontuação é heurística e não é probabilidade.
- Ausência de alerta não significa segurança.
- QR Pix decodificado não confirma beneficiário nem pagamento.
- Imagem de comprovante não confirma liquidação.
- Voz sintética não pode ser determinada com certeza por um detector isolado.

## Antes de produção

Realizar threat modeling, revisão de código, testes de segurança, controle de abuso, rate limiting, gestão de segredos, HTTPS, monitoramento sem dados pessoais e avaliação de impacto à proteção de dados quando aplicável.


## QR Shield

- O conteúdo do QR é decodificado localmente pela API e não é executado.
- URLs extraídas são inspecionadas estaticamente; não há navegação, resolução DNS nem seguimento de redirecionamentos.
- Um conteúdo com prefixo `000201` é classificado apenas como possível payload EMV/Pix. Não há validação de beneficiário, valor, cobrança ou liquidação.
- Indicadores heurísticos podem gerar falsos positivos e falsos negativos. A interface deve manter o aviso de que ausência de alertas não garante segurança.
