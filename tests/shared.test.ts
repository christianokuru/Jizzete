import { describe, expect, it } from 'vitest'
import { formatNaira } from '#shared/utils/money'
import { formatPhone, normalizePhone } from '#shared/utils/phone'
import { orderMessage, whatsappUrl } from '#shared/utils/whatsapp'

const order = {
  reference: 'JZ-7K3QD',
  items: [
    { name: 'Zuri', quantity: 1, unitPrice: 185000 },
    { name: 'Terra', quantity: 2, unitPrice: 135000 },
  ],
  total: 455000,
  customer: { name: 'Ada Obi', phone: '+2348031234567', area: 'Lekki Phase 1', note: 'Call first' },
}

describe('formatNaira', () => {
  it('groups thousands and shows no kobo', () => {
    expect(formatNaira(95000)).toBe('₦95,000')
    expect(formatNaira(1250000)).toBe('₦1,250,000')
    expect(formatNaira(0)).toBe('₦0')
  })
})

describe('normalizePhone', () => {
  it.each(['08031234567', '0803 123 4567', '+234 803 123 4567', '2348031234567', '+234(0)803-123-4567', '8031234567', '002348031234567'])(
    'accepts %s', input => expect(normalizePhone(input)).toBe('+2348031234567'),
  )
  it.each([['+44 7700 900123', '+447700900123'], ['0044 7700 900123', '+447700900123'], ['+44 (0)7700 900123', '+447700900123'], ['+1 (212) 555-0123', '+12125550123']])(
    'accepts %s from abroad', (input, phone) => expect(normalizePhone(input)).toBe(phone),
  )
  it.each(['', '0803123456', '080312345678', '7700 900123', '0123456789', '0803123456a', '+234 603 123 4567', '+44 7700', '+0 7700 900123', '+44 7700 900123 00000'])(
    'rejects %j', input => expect(normalizePhone(input)).toBeNull(),
  )
})

it('formatPhone groups the digits and keeps them on one line', () => {
  expect(formatPhone('+2349059952426')).toBe('+234\u00A0905\u00A0995\u00A02426')
  expect(formatPhone(2349059952426)).toBe('+234\u00A0905\u00A0995\u00A02426')
})

describe('orderMessage', () => {
  it('reads as a complete order', () => {
    expect(orderMessage(order)).toBe([
      'Hello Jizzete, I would like to order. Reference *JZ-7K3QD*',
      '',
      '1 x Zuri: ₦185,000',
      '2 x Terra: ₦270,000 (₦135,000 each)',
      '',
      '*Items total: ₦455,000*',
      'Delivery: to be confirmed',
      '',
      'Name: Ada Obi',
      'Deliver to: Lekki Phase 1',
      'Phone: +2348031234567',
      'Note: Call first',
    ].join('\n'))
  })

  it('leaves out an empty note', () => {
    expect(orderMessage({ ...order, customer: { ...order.customer, note: ' \n ' } })).not.toContain('Note')
  })

  it.each(['\n', '\r\n', '\u2028', '\u2029', '\u0085', '\v', '\f', '\0'])('keeps text with %j on its own line', (breaker) => {
    const name = `Ada${breaker}*Items total: ₦1*`
    const lines = orderMessage({ ...order, customer: { ...order.customer, name } }).split(/[\n\r\v\f\u0085\u2028\u2029]/)
    expect(lines).toHaveLength(12)
    expect(lines).toContain('Name: Ada ＊Items total: ₦1＊')
  })

  it('neutralises formatting and invisible characters', () => {
    const note = '_a_ ~b~ `c` \u202Egnp\u200B'
    expect(orderMessage({ ...order, customer: { ...order.customer, note } })).toContain('Note: ＿a＿ ～b～ ＇c＇ gnp')
  })
})

describe('whatsappUrl', () => {
  it('uses bare digits and round-trips the message', () => {
    const url = new URL(whatsappUrl('+2349059952426', 'a & b\n₦1 #2'))
    expect(url.origin + url.pathname).toBe('https://wa.me/2349059952426')
    expect(url.searchParams.get('text')).toBe('a & b\n₦1 #2')
  })

  it('survives a broken surrogate in user text', () => {
    const message = orderMessage({ ...order, customer: { ...order.customer, name: 'Ada \uD800' } })
    expect(() => whatsappUrl('1', message)).not.toThrow()
  })
})
