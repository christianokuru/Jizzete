<script setup lang="ts">
const { count } = useBag()
</script>

<template>
  <header class="sticky top-0 z-30 flex h-header items-center justify-between bg-night pr-[calc(var(--spacing-gutter)-0.75rem)] pl-gutter">
    <NuxtLink to="/" class="-ml-1 flex h-11 items-center gap-1.5 font-display text-name" aria-label="Jizzete, home">
      <SiteMark class="size-7" />
      Jizzete
    </NuxtLink>
    <nav class="flex text-sm sm:text-base" aria-label="Main">
      <NuxtLink v-for="link in [{ to: '/lamps', label: 'Lamps' }, { to: '/studio', label: 'Studio' }]" :key="link.to" :to="link.to" class="nav-link">
        <span>{{ link.label }}</span>
      </NuxtLink>
      <NuxtLink to="/bag" class="nav-link">
        <span>Bag</span><span v-if="count" class="ml-1.5 text-lit tabular-nums" aria-hidden="true">{{ count }}</span>
        <span class="sr-only" aria-live="polite">{{ count ? `${count} in your bag` : '' }}</span>
      </NuxtLink>
    </nav>
  </header>
</template>

<style scoped>
@reference "~/assets/css/main.css";

.nav-link {
  @apply flex h-11 items-center px-3 hover:text-lit;
}

.nav-link.router-link-active > :first-child {
  @apply underline decoration-1 underline-offset-8;
}
</style>
