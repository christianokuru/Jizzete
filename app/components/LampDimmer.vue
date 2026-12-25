<script setup lang="ts">
const { glideMs = 0 } = defineProps<{ label: string, glideMs?: number }>()
const level = defineModel<number>({ required: true })

const reading = computed(() => (level.value === 0 ? 'Off' : level.value === 100 ? 'Full' : `${level.value}%`))
const glide = computed(() => ({ transitionDuration: `${glideMs}ms` }))
</script>

<template>
  <label class="relative z-10 block overflow-x-clip border-t-2 border-seam px-gutter pt-6 pb-1 text-sm text-ash select-none">
    <span class="flex justify-between gap-4">
      <span>{{ label }}</span>
      <span class="text-bone tabular-nums" aria-hidden="true">{{ reading }}</span>
    </span>
    <input
      v-model.number="level"
      type="range"
      min="0"
      max="100"
      :aria-valuetext="reading"
      class="dimmer peer absolute inset-x-[calc(var(--spacing-gutter)-1.125rem)] -top-7 h-13.5 cursor-grab touch-pan-y appearance-none bg-transparent opacity-0 active:cursor-grabbing"
    >
    <span class="pointer-events-none absolute inset-x-gutter -top-0.5 h-0.5 origin-left bg-lit transition-transform ease-in-out" :style="{ ...glide, transform: `scaleX(${level / 100})` }" />
    <span class="knob pointer-events-none absolute inset-x-gutter -top-0.5 transition-transform ease-in-out" :style="{ ...glide, transform: `translateX(${level}%)` }">
      <span class="absolute -top-[0.8125rem] -left-3.5 size-7 rounded-full bg-night inset-ring-2 inset-ring-ash">
        <span class="block size-full rounded-full bg-lit transition-opacity ease-in-out" :style="{ ...glide, opacity: level / 100 }" />
      </span>
    </span>
  </label>
</template>

<style scoped>
/* The native thumb is invisible but stays large, so it can be grabbed without precision. */
.dimmer::-webkit-slider-thumb {
  appearance: none;
  width: 2.25rem;
  height: 3.375rem;
}

.dimmer::-moz-range-thumb {
  border: 0;
  width: 2.25rem;
  height: 3.375rem;
}

.dimmer:focus-visible ~ .knob > span {
  outline: 2px solid var(--color-lit);
  outline-offset: 4px;
}
</style>
