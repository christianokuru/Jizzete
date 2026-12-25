<script setup lang="ts">
import type { NuxtError } from '#app'

const { error } = defineProps<{ error: NuxtError }>()
const missing = computed(() => error.statusCode === 404)

useSeoMeta({ title: () => (missing.value ? 'Page not found' : 'Something went wrong'), robots: 'noindex' })
</script>

<template>
  <div class="flex min-h-svh flex-col">
    <SiteHeader />
    <main class="flex grow flex-col justify-end px-gutter pb-16 md:pb-24">
      <SiteMark class="-ml-4 size-24 text-ash md:-ml-6 md:size-40 [&_circle]:fill-seam" />
      <h1 class="mt-8 max-w-2xl text-display">
        {{ missing ? 'There is no light in this room' : 'The lights went out on our side' }}
      </h1>
      <p class="mt-4 max-w-md text-ash">
        {{ missing ? 'The page you wanted has moved or never existed.' : `${error.message || 'Something broke.'} Your bag is safe. Try again in a minute.` }}
      </p>
      <div class="mt-8 flex flex-wrap gap-3">
        <UButton v-if="!missing" label="Try again" @click="clearError({ redirect: $route.fullPath })" />
        <UButton :variant="missing ? 'solid' : 'outline'" label="See the lamps" @click="clearError({ redirect: '/lamps' })" />
      </div>
    </main>
  </div>
</template>
