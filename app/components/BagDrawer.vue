<script setup lang="ts">
import { formatNaira } from '#shared/utils/money'

const { open } = useBag()
const { lines, total } = useBagLines()
const route = useRoute()
const router = useRouter()

/** The drawer fills a phone screen, so Back has to close it instead of leaving the page. */
let openedAt = ''
function closeOnBack() {
  openedAt = ''
  open.value = false
}
function trackHistory(isOpen: boolean) {
  if (isOpen) {
    openedAt = location.href
    router.push({ path: route.fullPath, force: true })
  }
  else if (openedAt === location.href) {
    openedAt = ''
    router.back()
  }
}
watch(open, trackHistory)
onMounted(() => {
  if (open.value) trackHistory(true)
  window.addEventListener('popstate', closeOnBack)
})
onUnmounted(() => window.removeEventListener('popstate', closeOnBack))

/** A link to the page underneath navigates nowhere, so it only closes the drawer. Other links close it on arrival. */
function closeIfHere(event: MouseEvent) {
  const link = (event.target as Element).closest('a')
  if (link?.pathname === route.path) open.value = false
}
</script>

<template>
  <USlideover v-model:open="open" title="Your bag" description="Lamps you have chosen" :close="{ variant: 'ghost', square: true }" :ui="{ description: 'sr-only' }">
    <template #body>
      <BagLines v-if="lines.length" :lines @click="closeIfHere" />
      <div v-else class="py-10">
        <p class="font-display text-title">
          Nothing in here yet.
        </p>
        <UButton to="/lamps" replace class="mt-6" label="See the lamps" />
      </div>
    </template>
    <template v-if="lines.length" #footer>
      <p class="flex items-baseline justify-between">
        <span>Total for lamps</span>
        <span class="text-name tabular-nums">{{ formatNaira(total) }}</span>
      </p>
      <p class="mt-1 text-sm text-ash">
        Plus delivery, {{ formatNaira(lagosDelivery.standard) }} in Lagos for most lamps. You pay after we confirm on WhatsApp.
      </p>
      <UButton to="/bag" replace block class="mt-4" label="Order these" />
    </template>
  </USlideover>
</template>
