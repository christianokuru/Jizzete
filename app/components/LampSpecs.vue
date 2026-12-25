<script setup lang="ts">
import type { Product } from '#shared/types/product'

const { product } = defineProps<{ product: Product }>()

const specs = computed(() => [
  { name: 'Materials', value: product.materials },
  // Keeps "D 51 cm" together when the line wraps
  { name: 'Size', value: product.dimensions.replace(/ (?=\d|cm)/g, '\u00A0') },
  { name: 'Bulb', value: product.bulb },
  { name: 'Dimmer', value: 'Included' },
  { name: 'Ready in', value: leadTime(product.type) },
  { name: 'Delivery', value: `${deliveryFee(product.type)}. Quoted for anywhere else` },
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
