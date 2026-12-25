export interface OrderRequest {
  /** Generated once per bag; a new bag needs a new id */
  id: string
  items: { slug: string, quantity: number }[]
  customer: { name: string, phone: string, area: string, note?: string }
}

export interface OrderResponse {
  reference: string
  whatsappUrl: string
}

/** One line of an order that cannot be sold, with a message the bag can show as is */
export interface OrderItemProblem {
  slug: string
  reason: 'unknown' | 'sold-out'
  message: string
}

/** `data` of a failed POST /api/orders: `fields` on 400, `items` on 422 */
export interface OrderErrorData {
  fields?: Record<string, string>
  items?: OrderItemProblem[]
}
