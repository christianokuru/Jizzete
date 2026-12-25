import { relations, sql } from 'drizzle-orm'
import { boolean, check, integer, pgTable, primaryKey, smallint, text, timestamp, uuid } from 'drizzle-orm/pg-core'
import { productTypes } from '../../shared/types/product'

export const orderStatuses = ['new', 'confirmed', 'paid', 'delivered', 'cancelled'] as const

const oneOf = (values: readonly string[]) => sql.raw(values.map(value => `'${value}'`).join(', '))

export const products = pgTable('products', {
  slug: text().primaryKey(),
  name: text().notNull(),
  meaning: text().notNull(),
  type: text({ enum: productTypes }).notNull(),
  summary: text().notNull(),
  description: text().notNull(),
  price: integer().notNull(),
  materials: text().notNull(),
  dimensions: text().notNull(),
  bulb: text().notNull(),
  wall: text().notNull(),
  available: boolean().notNull().default(true),
  pairsWith: text('pairs_with').array().notNull().default([]),
  sortOrder: smallint('sort_order').notNull(),
}, table => [
  check('products_slug_format', sql`${table.slug} ~ '^[a-z0-9-]{1,40}$'`),
  check('products_type', sql`${table.type} in (${oneOf(productTypes)})`),
  check('products_price_positive', sql`${table.price} > 0`),
  check('products_wall_hex', sql`${table.wall} ~ '^#[0-9a-f]{6}$'`),
])

export const orders = pgTable('orders', {
  id: uuid().primaryKey(),
  reference: text().notNull().unique(),
  customerName: text('customer_name').notNull(),
  customerPhone: text('customer_phone').notNull(),
  customerArea: text('customer_area').notNull(),
  customerNote: text('customer_note'),
  total: integer().notNull(),
  status: text({ enum: orderStatuses }).notNull().default('new'),
  createdAt: timestamp('created_at', { withTimezone: true }).notNull().defaultNow(),
}, table => [
  check('orders_total_positive', sql`${table.total} > 0`),
  check('orders_status', sql`${table.status} in (${oneOf(orderStatuses)})`),
])

export const orderItems = pgTable('order_items', {
  orderId: uuid('order_id').notNull().references(() => orders.id, { onDelete: 'cascade' }),
  productSlug: text('product_slug').notNull().references(() => products.slug, { onUpdate: 'cascade' }),
  name: text().notNull(),
  unitPrice: integer('unit_price').notNull(),
  quantity: smallint().notNull(),
}, table => [
  primaryKey({ columns: [table.orderId, table.productSlug] }),
  check('order_items_price_positive', sql`${table.unitPrice} > 0`),
  check('order_items_quantity', sql`${table.quantity} between 1 and 20`),
])

export const orderRelations = relations(orders, ({ many }) => ({ items: many(orderItems) }))

export const orderItemRelations = relations(orderItems, ({ one }) => ({
  order: one(orders, { fields: [orderItems.orderId], references: [orders.id] }),
}))
