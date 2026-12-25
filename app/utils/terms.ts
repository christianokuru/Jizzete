import type { Product } from '#shared/types/product'
import { formatNaira } from '#shared/utils/money'

/** What the shop promises. Pages read it from here, so a changed fee or lead time changes everywhere. */
export const lagosDelivery = { standard: 15_000, floor: 45_000 }

export function leadTime(type: Product['type']) {
  return type === 'floor' ? '5 to 6 weeks' : '3 to 4 weeks'
}

export function deliveryFee(type: Product['type']) {
  return type === 'floor' ? `${formatNaira(lagosDelivery.floor)} in Lagos, set up in your room` : `${formatNaira(lagosDelivery.standard)} in Lagos`
}
