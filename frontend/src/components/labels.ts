import type { Mode } from '../types'

export const MODULES: { mode: Mode; name: string; tag: string; desc: string; icon: string }[] = [
  { mode: 'qr', name: 'QR Shield', tag: 'QR Code', desc: 'Leia um QR Code e veja para onde ele leva, sem abrir o link.', icon: '▦' },
  { mode: 'url', name: 'Link Shield', tag: 'Link', desc: 'Inspeção estática de endereços: HTTPS, domínio, encurtadores e mais.', icon: '↗' },
  { mode: 'message', name: 'Message Shield', tag: 'Mensagem', desc: 'Detecta urgência, pedidos de senha, Pix e outros sinais de golpe.', icon: '☷' },
  { mode: 'image', name: 'Image Shield', tag: 'Imagem', desc: 'Procura QR Codes em imagens PNG, JPEG ou WEBP.', icon: '▧' }
]

export const LEVEL_LABEL: Record<string, string> = {
  low: 'Risco baixo',
  moderate: 'Risco moderado',
  high: 'Risco alto',
  critical: 'Risco crítico',
  inconclusive: 'Inconclusivo'
}

export const TYPE_LABEL: Record<string, string> = {
  url: 'Link',
  message: 'Mensagem',
  qr_code: 'QR Code',
  image: 'Imagem'
}

export const SEVERITY_LABEL: Record<string, string> = {
  info: 'Informativo',
  low: 'Baixo',
  medium: 'Médio',
  high: 'Alto'
}

export const SOURCE_LABEL: Record<string, string> = {
  link_shield: 'Link Shield',
  message_shield: 'Message Shield',
  qr_shield: 'QR Shield',
  image_shield: 'Image Shield'
}

export const PAYLOAD_LABEL: Record<string, string> = {
  url: 'Endereço web (URL)',
  pix_emv: 'Possível pagamento Pix',
  text_or_other: 'Texto ou outro conteúdo'
}
