<script setup lang="ts">
defineProps<{ reference: string, whatsappUrl: string }>()
defineEmits<{ edit: [], clear: [] }>()

const heading = useTemplateRef('heading')
onMounted(() => heading.value?.focus())
</script>

<template>
  <div>
    <h2 ref="heading" tabindex="-1" class="text-title focus:outline-none">
      Your order <span class="whitespace-nowrap">{{ reference }}</span> is ready
    </h2>
    <p class="mt-4 max-w-md">
      WhatsApp should have opened with the order written out. Press send there, and we reply to confirm the delivery fee and the date.
    </p>
    <p class="mt-6 text-ash">
      WhatsApp did not open?
    </p>
    <UButton :to="whatsappUrl" external block class="mt-3" label="Open it again" />
    <div class="mt-4 flex flex-wrap justify-between gap-x-6 text-sm">
      <button type="button" class="min-h-11 text-link" @click="$emit('edit')">
        Change my details
      </button>
      <button type="button" class="min-h-11 text-link" @click="$emit('clear')">
        I sent it, empty my bag
      </button>
    </div>
  </div>
</template>
