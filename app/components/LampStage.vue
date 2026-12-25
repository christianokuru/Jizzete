<script setup lang="ts">
import type { Product } from '#shared/types/product'

const { product, hero, warmMs = 1600 } = defineProps<{
  product: Pick<Product, 'slug' | 'name' | 'wall'>
  hero?: boolean
  sizes?: string
  warmMs?: number
}>()

const { level, manual, glideMs, toggle, warmUp } = useDimmer()
const daylightReady = ref(false)

const canLight = computed(() => Boolean(lampImage(product.slug, 'main-on')))
const views = computed(() => {
  const frame = hero && lampImage(product.slug, 'hero-on') ? 'hero' : 'main'
  return { off: `${frame}-off`, on: `${frame}-on` } as const
})
</script>

<template>
  <section class="relative">
    <div class="stage relative overflow-hidden" @click="toggle">
      <LampImage
        class="absolute inset-0"
        :slug="product.slug"
        :wall="product.wall"
        :view="views.off"
        :wide-view="hero ? 'hero-wide-off' : undefined"
        :alt="`${product.name} lamp against a plaster wall`"
        :sizes
        priority
        @ready="daylightReady = true"
      />
      <LampImage
        v-if="daylightReady && canLight"
        class="absolute inset-0 transition-opacity ease-in-out will-change-[opacity]"
        :style="{ opacity: level / 100, transitionDuration: `${glideMs}ms` }"
        :slug="product.slug"
        :wall="product.wall"
        :view="views.on"
        :wide-view="hero ? 'hero-wide-on' : undefined"
        alt=""
        :sizes
        eager
        @ready="warmUp(warmMs)"
      />
    </div>
    <LampDimmer v-if="canLight" v-model="manual" :glide-ms :label="`Dim ${product.name}`" />
    <slot :lit="level > 45" :glide-ms="glideMs" />
  </section>
</template>
