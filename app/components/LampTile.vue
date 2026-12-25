<script setup lang="ts">
import type { Product } from '#shared/types/product'
import { formatNaira } from '#shared/utils/money'

const { product, big, view = 'main-on', daylight = 0, daylightWanted } = defineProps<{
  product: Product
  /** Spans two columns and two rows */
  big?: boolean
  view?: LampView
  sizes: string
  eager?: boolean
  /** How much daylight covers the lit picture, from 0 to 1 */
  daylight?: number
  /** Loads the daylight picture; false until someone reaches for the dimmer */
  daylightWanted?: boolean
}>()
</script>

<template>
  <li :class="{ 'col-span-2 row-span-2': big }">
    <NuxtLink :to="`/lamps/${product.slug}`" class="group flex h-full flex-col focus-visible:-outline-offset-2">
      <div class="relative aspect-4/5 grow">
        <LampImage class="absolute inset-0" :slug="product.slug" :view :wall="product.wall" :alt="`${product.name} lamp, lit`" :sizes :eager />
        <LampImage v-if="daylightWanted" class="absolute inset-0 will-change-[opacity]" :style="{ opacity: daylight }" :slug="product.slug" view="main-off" :wall="product.wall" alt="" :sizes />
      </div>
      <div class="px-3 pt-3 pb-7 md:px-4">
        <h3 class="text-name decoration-1 underline-offset-4 group-hover:underline">
          {{ product.name }}
        </h3>
        <p class="mt-1 text-sm text-ash">
          {{ product.meaning }}
        </p>
        <p class="mt-2 flex justify-between gap-2 text-sm tabular-nums">
          <span>{{ formatNaira(product.price) }}<span v-if="!product.available" class="text-ash">, sold out</span></span>
          <span class="text-ash"><span class="sr-only">Height </span>{{ lampHeight(product.dimensions) }}</span>
        </p>
      </div>
    </NuxtLink>
  </li>
</template>
