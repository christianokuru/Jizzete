<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router'

defineProps<{ to: RouteLocationRaw, active: boolean }>()
</script>

<template>
  <NuxtLink
    :to
    replace
    class="flex min-h-11 min-w-11 items-center gap-1.5 px-2.5 text-ash underline-offset-8 hover:text-bone data-active:text-lit data-active:underline"
    :data-active="active || undefined"
    :aria-current="active ? 'true' : undefined"
  >
    <slot />
  </NuxtLink>
</template>
