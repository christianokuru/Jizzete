import { describe, expect, it } from 'vitest'
import { fieldErrors, mergeItems, orderInput } from '../server/utils/order-input'
import { createReference, priceItems } from '../server/utils/orders'

const valid = {
  id: '3f0c5a52-6f0e-4a53-9d0f-0c6a1c0a7e11',
  items: [{ slug: 'zuri', quantity: 1 }],
  customer: { name: ' Ada\nObi ', phone: '0803 123 4567', area: 'Yaba' },
}
const errorsFor = (body: unknown) => fieldErrors(orderInput.safeParse(body).error!)

describe('orderInput', () => {
  it('cleans text, normalises the phone and drops client prices', () => {
    const items = [{ slug: 'zuri', quantity: 1, price: 1 }]
    expect(orderInput.parse({ ...valid, items, total: 1 })).toEqual({
      ...valid,
      customer: { name: 'Ada Obi', phone: '+2348031234567', area: 'Yaba' },
    })
  })

  it('merges repeated lamps and bounds the merged quantity', () => {
    expect(mergeItems([{ slug: 'a', quantity: 2 }, { slug: 'b', quantity: 1 }, { slug: 'a', quantity: 3 }]))
      .toEqual([{ slug: 'a', quantity: 5 }, { slug: 'b', quantity: 1 }])
    const items = [{ slug: 'zuri', quantity: 15 }, { slug: 'zuri', quantity: 6 }]
    expect(errorsFor({ ...valid, items })).toHaveProperty(['items.0.quantity'])
  })

  it.each([0, -1, 21, 1.5, '2', null])('rejects quantity %j', (quantity) => {
    expect(errorsFor({ ...valid, items: [{ slug: 'zuri', quantity }] })).toHaveProperty(['items.0.quantity'])
  })

  it('rejects empty and oversized bags', () => {
    expect(errorsFor({ ...valid, items: [] })).toHaveProperty('items')
    const items = Array.from({ length: 13 }, (_, index) => ({ slug: `lamp-${index}`, quantity: 1 }))
    expect(errorsFor({ ...valid, items })).toHaveProperty('items')
  })

  it('names every bad customer field', () => {
    const customer = { name: '\n\n', phone: '123', area: 'x'.repeat(121), note: 'x'.repeat(301) }
    expect(Object.keys(errorsFor({ ...valid, customer })))
      .toEqual(['customer.name', 'customer.phone', 'customer.area', 'customer.note'])
  })
})

describe('priceItems', () => {
  const catalogue = [
    { slug: 'zuri', name: 'Zuri', price: 185000, available: true },
    { slug: 'vesta', name: 'Vesta', price: 125000, available: false },
  ]

  it('totals from the catalogue', () => {
    expect(priceItems([{ slug: 'zuri', quantity: 3 }], catalogue)).toMatchObject({ total: 555000, problems: [] })
  })

  it('reports each lamp that cannot be sold', () => {
    const { problems } = priceItems([{ slug: 'vesta', quantity: 1 }, { slug: 'nope', quantity: 1 }], catalogue)
    expect(problems.map(({ slug, reason }) => [slug, reason])).toEqual([['vesta', 'sold-out'], ['nope', 'unknown']])
  })
})

it('creates readable references', () => {
  expect(createReference()).toMatch(/^JZ-[0-9A-HJKMNP-TV-Z]{5}$/)
})
