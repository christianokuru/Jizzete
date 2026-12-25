<script setup lang="ts">
import type { Product } from '#shared/types/product'

const { product } = defineProps<{ product: Product }>()

const specs = computed(() => [
  { name: 'Materials', value: product.materials },
  // Keeps "D 51 cm" together when the line wraps
  { name: 'Size', value: product.dimensions.replace(/ (?=\d|cm)/g, '\u00A0') },
  { name: 'Bulb', value: product.bulb },
  // The slider above the lamp must not promise a dimmer that the lamp does not have.
  ...(product.bulb.includes('dimmable') ? [] : [{ name: 'Dimming', value: 'Ask us before you order if you want to dim this one at home' }]),
])
</script>

<template>
  <dl class="text-sm">
    <div v-for="spec in specs" :key="spec.name" class="grid grid-cols-[6.5rem_1fr] border-t border-seam py-3 last:border-b">
      <dt class="text-ash">
        {{ spec.name }}
      </dt>
      <dd>{{ spec.value }}</dd>
    </div>
  </dl>
</template>
