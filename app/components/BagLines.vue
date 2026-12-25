<script setup lang="ts">
import type { Product } from '#shared/types/product'
import { formatNaira } from '#shared/utils/money'

const { problems } = defineProps<{
  lines: { slug: string, quantity: number, product?: Product, problem?: string }[]
  /** Messages from a refused order, by slug */
  problems?: Record<string, string>
}>()
const { setQuantity, remove } = useBag()

/** The pressed button disappears with its lamp, so keyboard and screen reader users need a new place to stand. */
async function removeLine(slug: string) {
  remove(slug)
  await nextTick()
  const place = list.value ?? document.querySelector<HTMLElement>('[role=dialog][data-state=open]') ?? document.getElementById('main')
  place?.focus()
}

/** The send button is far below the lines on a phone, so bring the refused lamp into view. */
const list = useTemplateRef('list')
watch(() => problems, async () => {
  await nextTick()
  list.value?.querySelector('[role=alert]')?.scrollIntoView({ block: 'center' })
})
</script>

<template>
  <ul ref="list" tabindex="-1" aria-label="Your lamps" class="focus:outline-none">
    <li v-for="{ slug, quantity, product, problem } in lines" :key="slug" class="grid grid-cols-[5.5rem_1fr] gap-4 border-b border-seam py-4">
      <LampImage v-if="product" class="aspect-4/5" :slug view="main-on" :wall="product.wall" alt="" sizes="88px" />
      <div class="col-start-2 flex min-w-0 flex-col">
        <div class="flex items-baseline justify-between gap-3">
          <h3 class="text-name">
            <NuxtLink v-if="product" :to="`/lamps/${slug}`" class="-my-2.5 inline-block py-2.5 hover:underline">{{ product.name }}</NuxtLink>
            <template v-else>{{ slug }}</template>
          </h3>
          <span v-if="product" class="tabular-nums">{{ formatNaira(product.price * quantity) }}</span>
        </div>
        <p v-if="product && quantity > 1" class="text-right text-sm text-ash tabular-nums">
          {{ formatNaira(product.price) }} each
        </p>
        <p v-if="problems?.[slug] ?? problem" class="mt-1 text-sm text-alarm" role="alert">
          {{ problems?.[slug] ?? problem }}
        </p>
        <p v-if="quantity >= maxQuantity" class="mt-1 text-sm text-ash">
          {{ maxQuantity }} is the most you can order here.
          <NuxtLink :to="{ path: '/studio', query: { lamp: slug } }" class="-my-2.5 inline-block py-2.5 text-link">Ask the studio for more</NuxtLink>
        </p>
        <div class="mt-auto flex items-center justify-between gap-3 pt-3">
          <QuantityStepper :model-value="quantity" :label="product?.name ?? slug" @update:model-value="setQuantity(slug, $event)" />
          <button type="button" class="min-h-11 px-1 text-sm text-link" :aria-label="`Remove ${product?.name ?? slug}`" @click="removeLine(slug)">
            Remove
          </button>
        </div>
      </div>
    </li>
  </ul>
</template>
