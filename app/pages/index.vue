<script setup lang="ts">
const products = await loadProducts()
const heroLamp = computed(() => products.value[0])

const large = ['gele', 'ina']

const tradePicture = computed(() => {
  const options = [['osupa', 'room-on'], ['okun', 'room-on'], ['ikoko', 'detail-on']] as const
  const [slug, view] = options.find(([slug, view]) => lampImage(slug, view)) ?? []
  const product = products.value.find(product => product.slug === slug)
  return product && view ? { slug: product.slug, wall: product.wall, view, alt: `${product.name}, lit` } : null
})

const steps = [
  { name: 'Choose', text: 'Put the lamps you want in your bag, then add your name, phone number and area.' },
  { name: 'Send', text: 'Your order opens in WhatsApp, already written. You only press send.' },
  { name: 'Agree', text: 'We reply with the delivery fee to your area and how long your lamp takes to make.' },
  { name: 'Pay', text: 'You pay once you are happy with both.' },
]

const whatsapp = useWhatsapp()
const tradeLink = whatsapp('Hello Jizzete, I would like to talk about lamps for a project. It is for: ')

usePageSeo({
  title: 'Sculptural lamps, made to order',
  description: 'Table, floor, wall and pendant lamps named in Yoruba and Hausa, each made to order. Choose here, agree delivery on WhatsApp, then pay.',
  path: '/',
})
</script>

<template>
  <div>
    <LampStage v-if="heroLamp" class="hero" :product="heroLamp" hero :warm-ms="2600">
      <template #default="{ lit, glideMs }">
        <!-- On wide screens this sits on the bare wall, above the furniture, and changes colour as the wall gets dark. -->
        <div
          class="px-gutter pt-3 lg:absolute lg:top-[clamp(2rem,9svh,8rem)] lg:max-w-[min(48vw,46rem)] lg:pt-0 lg:pr-0 lg:transition-colors lg:duration-300"
          :class="{ 'lg:text-night': !lit }"
          :style="{ transitionDelay: `${glideMs * 0.4}ms` }"
        >
          <h1 class="text-display">
            The evening starts when you switch it on.
          </h1>
          <p class="mt-3 lg:mt-6">
            Sculptural lamps, made to order.
          </p>
          <UButton to="/lamps" class="mt-5 lg:mt-8" label="See the lamps" />
        </div>
      </template>
    </LampStage>

    <LampFamily class="pt-20 md:pt-28" :products />

    <section class="pt-20 md:pt-28" aria-labelledby="collection">
      <h2 id="collection" class="max-w-xl px-gutter text-title">
        Every lamp has a Yoruba or Hausa name, and most of them look like it.
      </h2>
      <ul class="mt-8 grid grid-flow-dense grid-cols-2 gap-x-0.5 md:mt-12 md:grid-cols-4">
        <LampTile
          v-for="product in products"
          :key="product.slug"
          :product
          :big="large.includes(product.slug)"
          :view="product === heroLamp ? 'detail-on' : 'main-on'"
          :class="{ 'md:col-start-3': product.slug === large[1] }"
          :sizes="large.includes(product.slug) ? '(min-width: 768px) 50vw, 100vw' : '(min-width: 768px) 25vw, 50vw'"
        />
        <li class="col-span-2 flex flex-col justify-end border-t border-seam px-gutter pt-8 pb-7 md:px-4">
          <p class="max-w-sm font-display text-title">
            Need one taller, darker, or forty the same?
          </p>
          <NuxtLink to="/studio" class="mt-2 inline-flex min-h-11 items-center text-sm text-link">Ask the studio</NuxtLink>
        </li>
      </ul>
    </section>

    <section class="grid gap-x-12 gap-y-8 px-gutter py-20 md:grid-cols-12 md:py-28" aria-labelledby="ordering">
      <div class="md:col-span-5">
        <h2 id="ordering" class="text-title">
          Nothing to pay until we have agreed everything
        </h2>
        <NuxtLink to="/delivery" class="mt-3 inline-flex min-h-11 items-center text-link">Delivery and payment</NuxtLink>
      </div>
      <ol class="md:col-span-7 lg:col-span-6 lg:col-start-7">
        <li v-for="step in steps" :key="step.name" class="grid grid-cols-[4.75rem_1fr] items-baseline gap-x-4 border-t border-seam py-4 last:border-b">
          <h3 class="text-name">
            {{ step.name }}
          </h3>
          <p class="text-ash">
            {{ step.text }}
          </p>
        </li>
      </ol>
    </section>

    <section class="bg-ember md:grid md:grid-cols-2" aria-labelledby="trade">
      <LampImage v-if="tradePicture" class="aspect-4/3 md:order-last md:aspect-auto md:min-h-[36rem]" v-bind="tradePicture" sizes="(min-width: 768px) 50vw, 100vw" />
      <div class="px-gutter py-14 md:self-end md:py-20">
        <h2 id="trade" class="max-w-xl text-title">
          Lighting a hotel, a client’s house, or somebody’s birthday?
        </h2>
        <p class="mt-5 max-w-[34rem] text-ash">
          We make lamps in other sizes and finishes, and in quantity. Interior designers, hotels and gift buyers can talk to us directly about the project, the date and the budget.
        </p>
        <div class="mt-8 flex flex-col gap-3 lg:flex-row">
          <UButton :to="tradeLink" external label="Talk to us on WhatsApp" />
          <UButton to="/studio" variant="outline" label="How the studio works" />
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero :deep(.stage) {
  height: min(125vw, 51svh);
}

/* Tablets crop the wide picture; this keeps the vase from showing as a sliver at the edge. */
@media (min-width: 40rem) and (max-width: 63.99rem) {
  .hero :deep(.stage img) {
    object-position: 42% 50%;
  }
}

@media (min-width: 64rem) {
  .hero :deep(.stage) {
    height: calc(100svh - var(--spacing-header) - 4rem);
    min-height: 32rem;
  }
}
</style>
