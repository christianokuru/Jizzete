<script setup lang="ts">
defineProps<{ label: string }>()
const quantity = defineModel<number>({ required: true })
</script>

<template>
  <div class="inline-flex items-center rounded-control inset-ring inset-ring-seam" role="group" :aria-label="`Quantity, ${label}`">
    <UButton icon="i-jz-minus" variant="ghost" square aria-label="One fewer" :disabled="quantity <= 1" class="disabled:text-seam" @click="quantity--" />
    <span class="min-w-8 text-center tabular-nums" aria-live="polite">{{ quantity }}</span>
    <UButton icon="i-jz-plus" variant="ghost" square aria-label="One more" :disabled="quantity >= maxQuantity" class="disabled:text-seam" @click="quantity++" />
  </div>
</template>
