import { z } from 'zod'
import { normalizePhone } from '#shared/utils/phone'
import { toSingleLine } from '#shared/utils/whatsapp'

export const maxLines = 12
export const maxQuantity = 20

const line = (label: string, min: number, max: number) => z
  .string({ error: `Enter ${label}.` })
  .max(max, `Keep it under ${max} characters.`)
  .transform(toSingleLine)
  .pipe(z.string().min(min, `Enter ${label}.`))

const item = z.object({
  slug: z.string().regex(/^[a-z0-9-]{1,40}$/, 'Unknown lamp.'),
  quantity: z.int().min(1, 'Order at least one.').max(maxQuantity, `Order ${maxQuantity} or fewer of one lamp.`),
})

type Item = z.infer<typeof item>

export function mergeItems(items: Item[]): Item[] {
  const quantities = new Map<string, number>()
  for (const { slug, quantity } of items) {
    quantities.set(slug, (quantities.get(slug) ?? 0) + quantity)
  }
  return [...quantities].map(([slug, quantity]) => ({ slug, quantity }))
}

export const orderInput = z.object({
  id: z.uuid('Refresh the page and try again.').toLowerCase(),
  items: z.array(item)
    .min(1, 'Your bag is empty.')
    .max(maxLines, `Order ${maxLines} or fewer different lamps at once.`)
    .transform(mergeItems)
    .pipe(z.array(item)),
  customer: z.object({
    name: line('your name', 2, 80),
    phone: z.string({ error: 'Enter your phone number.' }).max(30, 'Enter a Nigerian mobile number.').transform((value, ctx) => {
      const phone = normalizePhone(value)
      if (phone) return phone
      ctx.addIssue({ code: 'custom', message: 'Enter a Nigerian mobile number, like 0803 123 4567.' })
      return z.NEVER
    }),
    area: line('your area', 2, 120),
    note: z.string().max(300, 'Keep it under 300 characters.').transform(toSingleLine).nullish(),
  }),
})

export type OrderInput = z.output<typeof orderInput>

/** First message per field, keyed by path: `customer.phone`, `items.0.quantity` */
export function fieldErrors(error: z.ZodError) {
  const fields: Record<string, string> = {}
  for (const { path, message } of error.issues) {
    fields[path.join('.')] ??= message
  }
  return fields
}
