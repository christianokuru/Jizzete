<script setup lang="ts">
const { open } = useBag()
const route = useRoute()
const drawerWanted = ref(false)
watch(open, () => (drawerWanted.value = true))
watch(() => route.fullPath, () => (open.value = false))
</script>

<template>
  <div class="flex min-h-svh flex-col">
    <a href="#main" class="absolute top-0 left-4 z-50 -translate-y-full bg-bone px-4 py-3 text-night focus:translate-y-2">Skip to content</a>
    <SiteHeader />
    <main id="main" class="grow focus:outline-none" tabindex="-1">
      <slot />
    </main>
    <SiteFooter />
    <LazyBagDrawer v-if="drawerWanted" />
  </div>
</template>
