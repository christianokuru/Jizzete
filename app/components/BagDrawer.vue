<script setup lang="ts">
import { formatNaira } from '#shared/utils/money'

const { open } = useBag()
const { lines, total } = useBagLines()
</script>

<template>
  <USlideover v-model:open="open" title="Your bag" description="Lamps you have chosen" :close="{ variant: 'ghost', square: true }" :ui="{ description: 'sr-only' }">
    <template #body>
      <BagLines v-if="lines.length" :lines />
      <div v-else class="py-10">
        <p class="font-display text-title">
          Nothing in here yet.
        </p>
        <UButton to="/lamps" class="mt-6" label="See the lamps" @click="open = false" />
      </div>
    </template>
    <template v-if="lines.length" #footer>
      <p class="flex items-baseline justify-between">
        <span>Total for lamps</span>
        <span class="text-name tabular-nums">{{ formatNaira(total) }}</span>
      </p>
      <p class="mt-1 text-sm text-ash">
        We confirm the delivery fee and lead time on WhatsApp before you pay.
      </p>
      <UButton to="/bag" block class="mt-4" label="Order these" @click="open = false" />
    </template>
  </USlideover>
</template>
