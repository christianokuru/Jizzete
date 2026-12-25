import { formatNaira } from './money'

export interface WhatsAppOrder {
  reference: string
  items: { name: string, quantity: number, unitPrice: number }[]
  total: number
  customer: { name: string, phone: string, area: string, note?: string | null }
}

const lookalikes: Record<string, string> = { '*': '＊', '_': '＿', '~': '～', '`': '＇' }

/** Collapses line breaks, control and invisible characters so text always stays on one line. */
export function toSingleLine(text: string) {
  return text.toWellFormed().replace(/[\p{C}\p{Z}]+/gu, ' ').trim()
}

function plain(text: string) {
  return toSingleLine(text).replace(/[*_~`]/g, char => lookalikes[char]!)
}

export function orderMessage({ reference, items, total, customer }: WhatsAppOrder) {
  const lines = items.map(({ name, quantity, unitPrice }) => {
    const each = quantity > 1 ? ` (${formatNaira(unitPrice)} each)` : ''
    return `${quantity} x ${plain(name)}: ${formatNaira(unitPrice * quantity)}${each}`
  })
  const note = customer.note ? plain(customer.note) : ''

  return [
    `Hello Jizzete, I would like to order. Reference *${reference}*`,
    '',
    ...lines,
    '',
    `*Items total: ${formatNaira(total)}*`,
    'Delivery: to be confirmed',
    '',
    `Name: ${plain(customer.name)}`,
    `Deliver to: ${plain(customer.area)}`,
    `Phone: ${plain(customer.phone)}`,
    ...(note ? [`Note: ${note}`] : []),
  ].join('\n')
}

export function whatsappUrl(phone: string | number, message: string) {
  return `https://wa.me/${String(phone).replace(/\D/g, '')}?text=${encodeURIComponent(message)}`
}
