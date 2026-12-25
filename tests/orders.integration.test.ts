import { randomUUID } from 'node:crypto'
import { existsSync } from 'node:fs'
import { eq, inArray, like } from 'drizzle-orm'
import { drizzle } from 'drizzle-orm/node-postgres'
import { Pool } from 'pg'
import { afterAll, beforeAll, describe, expect, it } from 'vitest'
import * as schema from '../server/db/schema'
import { orderInput } from '../server/utils/order-input'
import { placeOrder } from '../server/utils/orders'

if (existsSync('.env')) process.loadEnvFile('.env')
const url = process.env.DATABASE_URL ?? ''
const isLocal = URL.canParse(url) && ['localhost', '127.0.0.1'].includes(new URL(url).hostname)

describe.skipIf(!isLocal)('placeOrder', () => {
  const pool = new Pool({ connectionString: url })
  const db = drizzle(pool, { schema })
  const { orders, products } = schema
  const ids: string[] = []

  const lamp = {
    type: 'table', meaning: 'x', summary: 'x', description: 'x', materials: 'x',
    dimensions: 'x', bulb: 'x', wall: '#000000', sortOrder: 99,
  } as const

  function order(slugs: string[], extra = {}) {
    const id = randomUUID()
    ids.push(id)
    const items = slugs.map(slug => ({ slug, quantity: 2, ...extra }))
    return orderInput.parse({ id, items, customer: { name: 'Test Buyer', phone: '08031234567', area: 'Yaba' } })
  }

  async function cleanUp() {
    if (ids.length) await db.delete(orders).where(inArray(orders.id, ids))
    await db.delete(products).where(like(products.slug, 'test-%'))
  }

  beforeAll(async () => {
    await cleanUp()
    await db.insert(products).values([
      { ...lamp, slug: 'test-lit', name: 'Lit', price: 100000 },
      { ...lamp, slug: 'test-gone', name: 'Gone', price: 50000, available: false },
    ])
  })
  afterAll(async () => {
    await cleanUp()
    await pool.end()
  })

  it('prices from the database, whatever the client sends', async () => {
    const { order: placed } = await placeOrder(db, order(['test-lit'], { price: 1, unitPrice: 1 }))
    expect(placed).toMatchObject({ total: 200000, status: 'new', customerPhone: '+2348031234567' })
    expect(placed!.items).toMatchObject([{ name: 'Lit', unitPrice: 100000, quantity: 2 }])
  })

  it('returns the same order for simultaneous and later repeats', async () => {
    const input = order(['test-lit'])
    const results = await Promise.all(Array.from({ length: 6 }, () => placeOrder(db, input)))
    results.push(await placeOrder(db, input))
    expect(new Set(results.map(result => result.order!.reference)).size).toBe(1)
    expect(results.every(result => result.order!.items.length === 1)).toBe(true)
    expect(await db.$count(orders, eq(orders.id, input.id))).toBe(1)
  })

  it('rejects sold out and unknown lamps without storing anything', async () => {
    const input = order(['test-lit', 'test-gone', 'test-missing'])
    const { order: placed, problems } = await placeOrder(db, input)
    expect(placed).toBeUndefined()
    expect(problems!.map(({ slug, reason }) => [slug, reason]))
      .toEqual([['test-gone', 'sold-out'], ['test-missing', 'unknown']])
    expect(await db.$count(orders, eq(orders.id, input.id))).toBe(0)
  })
})
