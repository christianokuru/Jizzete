<script setup lang="ts">
import type { Product } from '#shared/types/product'
import { formatNaira } from '#shared/utils/money'

const { products } = defineProps<{ products: Product[] }>()
const { add, addAll } = useBag()

const available = computed(() => products.filter(product => product.available))
const total = computed(() => available.value.reduce((sum, product) => sum + product.price, 0))
</script>

<template>
  <section aria-labelledby="pairs">
    <h2 id="pairs" class="px-gutter text-title">
      Looks right beside it
    </h2>
    <ul class="mt-6 grid grid-cols-1 gap-0.5 md:mt-10 md:grid-cols-3">
      <li v-for="product in products" :key="product.slug" class="grid grid-cols-[38%_minmax(0,1fr)] md:grid-cols-1 md:grid-rows-[auto_1fr]">
        <NuxtLink :to="`/lamps/${product.slug}`" tabindex="-1" aria-hidden="true">
          <LampImage class="aspect-4/5 size-full" :slug="product.slug" view="main-on" :wall="product.wall" alt="" sizes="(min-width: 768px) 33vw, 38vw" />
        </NuxtLink>
        <div class="flex flex-col items-start p-5">
          <h3 class="text-name">
            <NuxtLink :to="`/lamps/${product.slug}`" class="-my-2.5 inline-block py-2.5 hover:underline">{{ product.name }}</NuxtLink>
          </h3>
          <p class="mt-1 text-sm text-ash">
            {{ product.summary }}
          </p>
          <div class="mt-auto flex w-full flex-wrap items-center justify-between gap-x-4 gap-y-2 pt-4">
            <span class="tabular-nums">{{ formatNaira(product.price) }}</span>
            <UButton v-if="product.available" variant="outline" class="min-h-11 px-4 py-2" label="Add" :aria-label="`Add ${product.name} to your bag`" @click="add(product.slug)" />
            <span v-else class="text-sm text-ash">Sold out</span>
          </div>
        </div>
      </li>
    </ul>
    <div v-if="available.length > 1" class="px-gutter pt-8 md:pt-10">
      <UButton
        variant="outline"
        class="w-full sm:w-auto"
        :label="`Add ${available.length === 2 ? 'both' : `all ${available.length}`} for ${formatNaira(total)}`"
        @click="addAll(available.map(product => product.slug))"
      />
    </div>
  </section>
</template>
