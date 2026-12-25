export const productTypes = ['table', 'floor', 'pendant', 'wall'] as const
export type ProductType = (typeof productTypes)[number]

export interface Product {
  slug: string
  name: string
  /** What the name means, e.g. "Pearl (French)" */
  meaning: string
  type: ProductType
  /** One line for listings */
  summary: string
  /** Two or three sentences for the product page */
  description: string
  /** Whole naira */
  price: number
  materials: string
  dimensions: string
  bulb: string
  /** Hex colour of the plaster behind the lamp */
  wall: string
  available: boolean
  /** Slugs that look right beside it */
  pairsWith: string[]
}
