import { getTableColumns } from 'drizzle-orm'
import { products } from '../db/schema'

const { sortOrder: _, ...columns } = getTableColumns(products)

/** The columns that make up the public Product type */
export const productColumns = columns
