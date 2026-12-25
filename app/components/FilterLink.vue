<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router'

defineProps<{ to: RouteLocationRaw, active: boolean }>()
</script>

<template>
  <NuxtLink
    :to
    replace
    class="flex min-h-11 items-center gap-1.5 px-2.5 text-ash hover:text-bone data-active:text-lit"
    :data-active="active || undefined"
    :aria-current="active ? 'true' : undefined"
  >
    <slot />
  </NuxtLink>
</template>
