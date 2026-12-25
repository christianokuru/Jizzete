import { eq } from 'drizzle-orm'
import type { Product } from '#shared/types/product'
import { products } from '../../db/schema'

export default defineEventHandler(async (event): Promise<Product> => {
  const slug = getRouterParam(event, 'slug') ?? ''
  if (/^[a-z0-9-]{1,40}$/.test(slug)) {
    const db = await useDb(event)
    const [product] = await db.select(productColumns).from(products).where(eq(products.slug, slug))
    if (product) return product
  }
  throw createError({ statusCode: 404, statusMessage: 'Not Found', message: 'We do not have a lamp by that name.' })
})
