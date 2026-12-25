<script setup lang="ts">
import { formatNaira } from '#shared/utils/money'

const { ready, clear } = useBag()
const { lines, total, error, refresh } = useBagLines()
const { sending, slow, failure, fields, itemProblems, sent, send } = useOrder()

const editing = ref(false)
watch(sending, () => (editing.value = false))

usePageSeo({ title: 'Your bag', description: 'Check your lamps and send the order on WhatsApp.', path: '/bag' })
useSeoMeta({ robots: 'noindex' })
</script>

<template>
  <div class="px-gutter pt-8 pb-20 md:pt-14">
    <h1 class="text-display">
      Your bag
    </h1>

    <p v-if="!ready" class="mt-6 min-h-[50svh] text-ash">
      Opening your bag
    </p>

    <div v-else-if="!lines.length" class="mt-6 min-h-[40svh]">
      <p class="max-w-md">
        It is empty. Lamps you add stay here, on this device, until you order them.
      </p>
      <UButton to="/lamps" class="mt-6" label="See the lamps" />
    </div>

    <div v-else class="mt-6 grid items-start gap-x-16 gap-y-12 lg:mt-10 lg:grid-cols-[1.2fr_1fr]">
      <section aria-labelledby="chosen">
        <h2 id="chosen" class="sr-only">
          Lamps you have chosen
        </h2>
        <div v-if="error" class="border-l-2 border-alarm pl-4" role="alert">
          <p>We could not load the prices. Your bag is safe.</p>
          <button type="button" class="min-h-11 text-link" @click="refresh()">
            Try again
          </button>
        </div>
        <template v-else>
          <BagLines class="border-t border-seam" :lines :problems="itemProblems" />
          <p class="mt-5 flex items-baseline justify-between">
            <span>Total for lamps</span>
            <span class="text-title font-display tabular-nums">{{ formatNaira(total) }}</span>
          </p>
          <p class="mt-1 max-w-md text-sm text-ash">
            Delivery in Lagos is {{ formatNaira(lagosDelivery.standard) }} for the whole order, or {{ formatNaira(lagosDelivery.floor) }} with a floor lamp. We quote anywhere else on WhatsApp before you pay.
          </p>
        </template>
      </section>

      <section class="lg:sticky lg:top-24" aria-label="Order">
        <OrderSent v-if="sent?.reference && sent.whatsappUrl && !editing" :reference="sent.reference" :whatsapp-url="sent.whatsappUrl" @edit="editing = true" @clear="clear" />
        <template v-else>
          <h2 class="mb-6 text-title">
            Your details
          </h2>
          <OrderForm :sending :slow :failure :fields @send="send" />
        </template>
      </section>
    </div>
  </div>
</template>
