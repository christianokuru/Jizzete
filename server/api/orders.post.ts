import type { OrderErrorData, OrderResponse } from '#shared/types/order'
import { orderMessage, whatsappUrl } from '#shared/utils/whatsapp'

export default defineEventHandler(async (event): Promise<OrderResponse> => {
  assertSameOrigin(event)
  await limitOrders(event)

  const input = orderInput.safeParse(await readSmallJson(event))
  if (!input.success) {
    throw createError({
      statusCode: 400,
      statusMessage: 'Bad Request',
      message: 'Check the details and try again.',
      data: { fields: fieldErrors(input.error) } satisfies OrderErrorData,
    })
  }

  const { order, problems } = await useDb(event).then(db => placeOrder(db, input.data)).catch((error) => {
    // Only the code: Drizzle puts query parameters, here the customer's details, in its messages.
    console.error('Order not saved', error.cause?.code ?? error.code)
    throw createError({ statusCode: 503, statusMessage: 'Service Unavailable', message: 'We could not save your order. Try again in a moment.' })
  })
  if (!order) {
    throw createError({
      statusCode: 422,
      statusMessage: 'Unprocessable Content',
      message: 'Some lamps in your bag cannot be ordered.',
      data: { items: problems } satisfies OrderErrorData,
    })
  }

  const message = orderMessage({
    reference: order.reference,
    items: order.items,
    total: order.total,
    customer: {
      name: order.customerName,
      phone: order.customerPhone,
      area: order.customerArea,
      note: order.customerNote,
    },
  })
  return {
    reference: order.reference,
    whatsappUrl: whatsappUrl(useRuntimeConfig(event).public.whatsappNumber, message),
  }
})
