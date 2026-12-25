import type { H3Event } from 'h3'

const maxBodyBytes = 8 * 1024

/** Browsers send Origin on every cross-site POST, so a missing one is refused too. */
export function assertSameOrigin(event: H3Event) {
  const origin = getHeader(event, 'origin') ?? ''
  if (!URL.canParse(origin) || new URL(origin).host !== getRequestHost(event)) {
    throw createError({ statusCode: 403, statusMessage: 'Forbidden', message: 'Place your order from the Jizzete website.' })
  }
}

/** Fails open when the binding is missing or errors: losing an order is worse than missing a limit. */
export async function limitOrders(event: H3Event) {
  const limiter = event.context.cloudflare?.env?.ORDER_LIMITER
  const key = getHeader(event, 'cf-connecting-ip')
  if (!limiter || !key) return

  const { success } = await limiter.limit({ key }).catch(() => ({ success: true }))
  if (!success) {
    setHeader(event, 'retry-after', 60)
    throw createError({ statusCode: 429, statusMessage: 'Too Many Requests', message: 'Too many orders at once. Wait a minute and try again.' })
  }
}

export async function readSmallJson(event: H3Event): Promise<unknown> {
  if (!getHeader(event, 'content-type')?.startsWith('application/json')) {
    throw createError({ statusCode: 415, statusMessage: 'Unsupported Media Type', message: 'Send the order as JSON.' })
  }
  const declaredBytes = Number(getHeader(event, 'content-length') ?? 0)
  const body = declaredBytes > maxBodyBytes ? undefined : await readRawBody(event)
  if (declaredBytes > maxBodyBytes || Buffer.byteLength(body ?? '') > maxBodyBytes) {
    throw createError({ statusCode: 413, statusMessage: 'Content Too Large', message: 'That order is too large to send.' })
  }
  try {
    return JSON.parse(body ?? '')
  }
  catch {
    throw createError({ statusCode: 400, statusMessage: 'Bad Request', message: 'The order could not be read.' })
  }
}
