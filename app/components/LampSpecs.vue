<script setup lang="ts">
import type { Product } from '#shared/types/product'

const { product } = defineProps<{ product: Product }>()

const specs = computed(() => [
  { name: 'Materials', value: product.materials },
  { name: 'Size', value: product.dimensions },
  { name: 'Bulb', value: product.bulb },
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
