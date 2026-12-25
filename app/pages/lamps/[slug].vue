<script setup lang="ts">
import { formatNaira } from '#shared/utils/money'

const route = useRoute()
const products = await loadProducts()
const bySlug = (slug: unknown) => products.value.find(product => product.slug === slug)

if (!bySlug(route.params.slug)) {
  throw createError({ statusCode: 404, message: 'We do not have a lamp by that name.', fatal: true })
}
const product = computed(() => bySlug(route.params.slug)!)
const pairs = computed(() => product.value.pairsWith.flatMap(slug => bySlug(slug) ?? []))
const gallery = computed(() => ([
  { view: 'room-on', alt: `${product.value.name} lit in a room` },
  { view: 'detail-on', alt: `Close view of ${product.value.name}, lit` },
] as const).filter(({ view }) => lampImage(product.value.slug, view)))

const { add } = useBag()
const quantity = ref(1)
const whatsapp = useWhatsapp()
const siteUrl = useSiteUrl()
const askLink = computed(() => whatsapp(`Hello Jizzete, I have a question about ${product.value.name} (${formatNaira(product.value.price)}). ${siteUrl(`/lamps/${product.value.slug}`)}`))

usePageSeo(() => ({
  title: `${product.value.name}, ${product.value.type} lamp`,
  description: `${product.value.summary} ${formatNaira(product.value.price)}, made to order. ${product.value.dimensions}.`,
  path: `/lamps/${product.value.slug}`,
  image: lampImage(product.value.slug, 'main-on') ? `/lamps/${product.value.slug}-share.jpg` : undefined,
}))
useProductSchema(product)
</script>

<template>
  <div>
    <div class="product flex flex-col md:grid">
      <LampStage :product sizes="(min-width: 768px) 58vw, 100vw" />

      <!-- On phones the pictures sit between the price and the details; on wide screens this is one sticky column. -->
      <div class="contents md:sticky md:top-header md:row-span-2 md:block md:max-w-[42rem] md:self-start md:px-gutter md:py-8 lg:py-14">
        <div class="px-gutter pt-6 pb-8 md:p-0">
          <h1 class="text-display">
            {{ product.name }}
          </h1>
          <p class="mt-2 font-display text-name text-ash italic">
            {{ product.meaning }}
          </p>
          <p class="mt-5 text-name tabular-nums">
            {{ formatNaira(product.price) }}<span v-if="!product.available" class="text-ash">, sold out for now</span>
          </p>
          <p class="mt-5 max-w-[34rem]">
            {{ product.description }}
          </p>
        </div>

        <div class="order-1 px-gutter pt-8 pb-14 md:p-0">
          <template v-if="product.available">
            <p class="max-w-[34rem] text-sm text-ash md:mt-6">
              Made for you in {{ leadTime(product.type) }}. Delivery is {{ deliveryFee(product.type) }}. If it arrives damaged, we replace it free.
            </p>
            <NuxtLink to="/delivery" class="inline-flex min-h-11 items-center text-sm text-link">Delivery, payment and returns</NuxtLink>
            <div class="mt-3 flex items-center gap-3">
              <QuantityStepper v-model="quantity" :label="product.name" />
              <UButton class="hidden grow md:inline-flex" label="Add to bag" @click="add(product.slug, quantity)" />
            </div>
          </template>
          <p v-else class="max-w-[34rem] text-ash md:mt-6">
            Ask us when we can make it again.
          </p>
          <UButton :to="askLink" external variant="outline" block class="mt-3" label="Ask about this lamp" />
          <ArLink :key="product.slug" :slug="product.slug" :name="product.name" class="mt-3" />

          <LampSpecs class="mt-10" :product />
          <p class="mt-6 max-w-[34rem]">
            Need another size or finish, or more than {{ maxQuantity }}?
            <NuxtLink :to="{ path: '/studio', query: { lamp: product.slug } }" class="-my-2.5 inline-block py-2.5 text-link">Ask the studio</NuxtLink>
          </p>
          <p class="mt-4 max-w-[34rem] text-sm text-ash">
            The pictures are 3D renders of our own design, not photographs.
          </p>
        </div>
      </div>

      <div v-if="gallery.length" class="flex snap-x snap-mandatory gap-0.5 overflow-x-auto md:mt-0.5 md:grid md:overflow-visible" :class="{ 'md:grid-cols-2': gallery.length > 1 }">
        <LampImage v-for="{ view, alt } in gallery" :key="view" class="aspect-4/5 w-[88%] shrink-0 snap-start md:w-auto" :slug="product.slug" :view :wall="product.wall" :alt sizes="(min-width: 768px) 29vw, 88vw" />
      </div>
    </div>

    <LampPairs v-if="pairs.length" class="py-16 md:py-24" :products="pairs" />

    <div v-if="product.available" class="sticky bottom-0 z-20 flex items-center justify-between gap-4 border-t border-seam bg-night px-gutter pt-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] md:hidden">
      <p class="leading-tight">
        <span class="block font-display text-name">{{ product.name }}</span>
        <span class="text-sm text-ash tabular-nums">{{ formatNaira(product.price * quantity) }}</span>
      </p>
      <UButton label="Add to bag" @click="add(product.slug, quantity)" />
    </div>
  </div>
</template>

<style scoped>
.product {
  --stage-height: max(30rem, calc(100svh - var(--spacing-header) - 4rem));

  /* The column stops growing before a short, wide screen would crop the lamp out of its picture. */
  grid-template-columns: min(57.5%, calc(var(--stage-height) * 0.97)) 1fr;
  grid-template-rows: auto 1fr;
}

.product :deep(.stage) {
  height: min(125vw, 66svh);
}

.product :deep(.stage img) {
  object-position: 50% 50%;
}

@media (min-width: 48rem) {
  .product :deep(.stage) {
    height: min(72vw, var(--stage-height));
  }
}
</style>
