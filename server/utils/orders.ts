import { eq, inArray } from 'drizzle-orm'
import type { OrderItemProblem } from '#shared/types/order'
import { orderItems, orders, products } from '../db/schema'
import type { Database } from './db'
import type { OrderInput } from './order-input'

type Item = OrderInput['items'][number]
type PricedProduct = Pick<typeof products.$inferSelect, 'slug' | 'name' | 'price' | 'available'>
type Transaction = Parameters<Parameters<Database['transaction']>[0]>[0]

const referenceAlphabet = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'

export function createReference() {
  const bytes = crypto.getRandomValues(new Uint8Array(5))
  return `JZ-${Array.from(bytes, byte => referenceAlphabet[byte % 32]).join('')}`
}

export function priceItems(items: Item[], catalogue: PricedProduct[]) {
  const bySlug = new Map(catalogue.map(product => [product.slug, product]))
  const problems: OrderItemProblem[] = []
  const lines: { productSlug: string, name: string, unitPrice: number, quantity: number }[] = []

  for (const { slug, quantity } of items) {
    const product = bySlug.get(slug)
    if (!product) {
      problems.push({ slug, reason: 'unknown', message: 'We no longer sell this lamp. Remove it to continue.' })
    }
    else if (!product.available) {
      problems.push({ slug, reason: 'sold-out', message: `${product.name} is sold out. Remove it to continue.` })
    }
    else {
      lines.push({ productSlug: slug, name: product.name, unitPrice: product.price, quantity })
    }
  }
  const total = lines.reduce((sum, line) => sum + line.unitPrice * line.quantity, 0)
  return { lines, problems, total }
}

function findOrder(tx: Transaction, id: string) {
  return tx.query.orders.findFirst({
    where: eq(orders.id, id),
    with: { items: { orderBy: orderItems.name } },
  })
}

/**
 * Creates the order, or returns the one already stored under this id. Every read stays inside
 * the transaction because Hyperdrive may cache reads made outside one.
 */
export function placeOrder(db: Database, { id, items, customer }: OrderInput) {
  return db.transaction(async (tx) => {
    const existing = await findOrder(tx, id)
    if (existing) return { order: existing }

    const catalogue = await tx
      .select({ slug: products.slug, name: products.name, price: products.price, available: products.available })
      .from(products)
      .where(inArray(products.slug, items.map(item => item.slug)))
    const { lines, problems, total } = priceItems(items, catalogue)
    if (problems.length) return { problems }

    // Also skips when a simultaneous request with the same id has just won.
    const inserted = await tx.insert(orders).values({
      id,
      reference: createReference(),
      customerName: customer.name,
      customerPhone: customer.phone,
      customerArea: customer.area,
      customerNote: customer.note || null,
      total,
    }).onConflictDoNothing({ target: orders.id }).returning({ id: orders.id })
    if (inserted.length) {
      await tx.insert(orderItems).values(lines.map(line => ({ orderId: id, ...line })))
    }
    return { order: (await findOrder(tx, id))! }
  })
}
