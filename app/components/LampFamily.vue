<script setup lang="ts">
import type { Product } from '#shared/types/product'
import areas from '~/assets/family.json'

const { products } = defineProps<{ products: Product[] }>()

/** Hanging lamps carry their label on the wall; the rest stand on something, so theirs goes below the picture. */
const lamps = computed(() => products.flatMap((product) => {
  const area = (areas as Record<string, { x: number, y: number, width: number, height: number }>)[product.slug]
  if (!area) return []
  const hangs = product.type === 'pendant' || product.type === 'wall'
  return {
    ...product,
    hangs,
    box: {
      left: `${area.x + area.width / 2}%`,
      top: `${area.y}%`,
      width: `${area.width}%`,
      bottom: hangs ? `${100 - area.y - area.height}%` : 'calc(var(--labels) * -1)',
    },
  }
}))
</script>

<template>
  <section v-if="lampImage('family', 'wide-on')" aria-labelledby="family">
    <div class="gap-x-12 px-gutter md:flex md:items-end md:justify-between">
      <h2 id="family" class="text-title">
        The whole family, at their real sizes
      </h2>
      <p class="mt-3 max-w-[26rem] text-ash">
        One room, everything to scale. The chair is 117&nbsp;cm tall. Choose a lamp to see it up close.
      </p>
    </div>
    <div class="mt-8 overflow-x-auto overscroll-x-contain md:mt-12" tabindex="0" role="group" aria-labelledby="family">
      <div class="family relative">
        <LampImage class="absolute inset-0" slug="family" view="wide-on" wall="#86705d" alt="All the lamps lit in one room, from a small owl to a crescent taller than the furniture" sizes="(min-width: 1280px) 100vw, 1280px" />
        <NuxtLink v-for="lamp in lamps" :key="lamp.slug" :to="`/lamps/${lamp.slug}`" class="group absolute min-w-12 -translate-x-1/2 focus-visible:-outline-offset-2" :style="lamp.box">
          <span class="absolute left-1/2 -translate-x-1/2 text-center text-xs whitespace-nowrap" :class="lamp.hangs ? 'top-full' : 'bottom-1'">
            <span class="block font-display text-base/tight decoration-1 underline-offset-4 group-hover:underline">{{ lamp.name }}</span>
            <span class="block tabular-nums" :class="{ 'text-ash': !lamp.hangs }">{{ lampHeight(lamp.dimensions) }}</span>
          </span>
        </NuxtLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.family {
  --labels: 3.75rem;

  aspect-ratio: 16 / 5;
  width: max(100%, 80rem);
  margin-bottom: var(--labels);
}
</style>
