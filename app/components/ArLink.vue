<script setup lang="ts">
const { slug, name } = defineProps<{ slug: string, name: string }>()

const link = shallowRef<ReturnType<typeof arLink>>(null)
onMounted(() => {
  link.value = arLink(slug, `${name} by Jizzete`)
})
</script>

<template>
  <div v-if="link" class="relative inline-flex min-h-12 items-center gap-2.5">
    <UIcon name="i-jz-room" class="size-6" />
    <span class="text-link" aria-hidden="true">See it in your room</span>
    <!-- iPhone opens the camera directly only when the link holds a single image. -->
    <a :href="link.href" :rel="link.rel" class="absolute inset-0"><img src="/icons/mark.svg" alt="See it in your room" class="size-full opacity-0"></a>
  </div>
</template>
