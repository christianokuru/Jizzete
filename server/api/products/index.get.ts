import type { Product } from '#shared/types/product'
import { products } from '../../db/schema'

export default defineEventHandler(async (event): Promise<Product[]> => {
  const db = await useDb(event)
  return db.select(productColumns).from(products).orderBy(products.sortOrder)
})
