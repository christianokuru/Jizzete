import { FetchError } from 'ofetch'
import type { OrderErrorData, OrderResponse } from '#shared/types/order'
import { normalizePhone } from '#shared/utils/phone'

/** Sends the bag, then hands over to WhatsApp. A retry of the same order reuses its id, so it is stored once. */
export function useOrder() {
  const { bag, save } = useBag()
  const sending = ref(false)
  const slow = ref(false)
  const failure = ref('')
  const fields = ref<Record<string, string>>({})
  const itemProblems = ref<Record<string, string>>({})

  const body = computed(() => JSON.stringify({ items: bag.value.items, customer: bag.value.customer }))
  /** Set once the current bag has been stored and until it changes */
  const sent = computed(() => (bag.value.order?.body === body.value && bag.value.order.whatsappUrl ? bag.value.order : undefined))

  function validate() {
    const { name, phone, area } = bag.value.customer
    fields.value = {
      ...(name.trim().length < 2 && { 'customer.name': 'Enter your name.' }),
      ...(!normalizePhone(phone) && { 'customer.phone': 'Enter a Nigerian mobile number, like 0803\u00A0123\u00A04567.' }),
      ...(area.trim().length < 2 && { 'customer.area': 'Enter your area or city.' }),
    }
    return Object.keys(fields.value).length === 0
  }

  function explain(error: unknown) {
    const response = error instanceof FetchError ? error.data as { message?: string, data?: OrderErrorData } | undefined : undefined
    fields.value = response?.data?.fields ?? {}
    const problems = response?.data?.items ?? []
    itemProblems.value = Object.fromEntries(problems.map(({ slug, message }) => [slug, message]))
    failure.value = problems.map(({ message }) => message).join(' ') || response?.message
      || (navigator.onLine ? 'The order did not reach us. Try again, it will not be sent twice.' : 'You are offline. Your bag is saved, so send it when you are back online.')
  }

  async function send() {
    if (sending.value) return
    failure.value = ''
    itemProblems.value = {}
    if (!validate()) return

    if (bag.value.order?.body !== body.value) {
      bag.value.order = { id: crypto.randomUUID(), body: body.value }
      save()
    }
    sending.value = true
    const slowTimer = setTimeout(() => (slow.value = true), 5000)
    try {
      const response = await $fetch<OrderResponse>('/api/orders', {
        method: 'POST',
        body: { id: bag.value.order.id, ...JSON.parse(body.value) },
        timeout: 40_000,
        retry: 0,
      })
      Object.assign(bag.value.order, response)
      save()
      location.href = response.whatsappUrl
    }
    catch (error) {
      explain(error)
    }
    finally {
      clearTimeout(slowTimer)
      slow.value = false
      sending.value = false
    }
  }

  return { sending, slow, failure, fields, itemProblems, sent, send }
}
