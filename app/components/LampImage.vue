<script setup lang="ts">
const { slug, view, wideView, priority, wall, sizes = '100vw' } = defineProps<{
  slug: string
  view: LampView
  /** Landscape render used from 640px up */
  wideView?: LampView
  wall: string
  alt: string
  sizes?: string
  /** The main picture of the page: preloaded, never lazy */
  priority?: boolean
  eager?: boolean
}>()
const emit = defineEmits<{ ready: [] }>()

const portrait = computed(() => lampImage(slug, view))
const landscape = computed(() => (wideView ? lampImage(slug, wideView) : null))
const img = useTemplateRef('img')

/** A picture that fails leaves the bare wall, and loads again when the connection returns. */
const failed = ref(false)
const attempt = ref(0)
function retry() {
  if (!failed.value) return
  failed.value = false
  attempt.value++
}

async function announce() {
  await img.value?.decode().catch(() => {})
  emit('ready')
}
onMounted(() => {
  if (img.value?.complete) img.value.naturalWidth ? announce() : (failed.value = true)
  window.addEventListener('online', retry)
})
onUnmounted(() => window.removeEventListener('online', retry))

if (priority && portrait.value) {
  const preload = { rel: 'preload', as: 'image', type: 'image/avif', fetchpriority: 'high', imagesizes: sizes } as const
  const { srcset } = portrait.value
  useHead({
    link: landscape.value
      ? [
          { ...preload, imagesrcset: srcset, media: '(max-width: 639.98px)' },
          { ...preload, imagesrcset: landscape.value.srcset, media: '(min-width: 640px)' },
        ]
      : [{ ...preload, imagesrcset: srcset }],
  })
}
</script>

<template>
  <picture class="block overflow-hidden" :style="{ backgroundColor: wall }">
    <source v-if="portrait && landscape" media="(min-width: 640px)" type="image/avif" :srcset="landscape.srcset" :sizes>
    <img
      v-if="portrait"
      :key="attempt"
      ref="img"
      class="size-full object-cover"
      :class="{ 'opacity-0': failed }"
      :src="portrait.src"
      :srcset="portrait.srcset"
      :sizes
      :alt
      width="1080"
      height="1350"
      decoding="async"
      :loading="priority || eager ? 'eager' : 'lazy'"
      :fetchpriority="priority ? 'high' : eager ? 'low' : undefined"
      draggable="false"
      @load="announce"
      @error="failed = true"
    >
    <span v-else class="block size-full" role="img" :aria-label="alt" />
  </picture>
</template>
