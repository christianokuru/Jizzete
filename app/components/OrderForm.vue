<script setup lang="ts">
const { fields } = defineProps<{ sending: boolean, slow: boolean, failure: string, fields: Record<string, string> }>()
const emit = defineEmits<{ send: [] }>()
const { bag } = useBag()

const form = useTemplateRef('form')
watch(() => fields, async () => {
  await nextTick()
  form.value?.querySelector<HTMLElement>('[aria-invalid=true]')?.focus()
})

const online = ref(true)
const readOnline = () => (online.value = navigator.onLine)
onMounted(() => {
  readOnline()
  window.addEventListener('online', readOnline)
  window.addEventListener('offline', readOnline)
})
onUnmounted(() => {
  window.removeEventListener('online', readOnline)
  window.removeEventListener('offline', readOnline)
})
</script>

<template>
  <form ref="form" novalidate class="grid gap-5" @submit.prevent="emit('send')">
    <UFormField label="Your name" name="name" :error="fields['customer.name']">
      <UInput v-model="bag.customer.name" autocomplete="name" autocapitalize="words" maxlength="80" />
    </UFormField>
    <UFormField label="Phone number" name="phone" :error="fields['customer.phone']" help="The number you use on WhatsApp, if you can.">
      <UInput v-model="bag.customer.phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="30" />
    </UFormField>
    <UFormField label="Area in Lagos, or your city" name="area" :error="fields['customer.area']" help="So we can work out the delivery fee.">
      <UInput v-model="bag.customer.area" autocomplete="address-level2" placeholder="Lekki Phase 1" maxlength="120" />
    </UFormField>
    <UFormField label="Note" name="note" hint="Optional" :error="fields['customer.note']">
      <UTextarea v-model="bag.customer.note" :rows="3" maxlength="300" placeholder="It is a gift, I need it by a date, I want another finish" />
    </UFormField>

    <div>
      <p v-if="!online" class="mb-4 border-l-2 border-alarm pl-4 text-sm" role="status">
        You are offline. Your bag and details are saved on this device, so you can send the order when you are back.
      </p>
      <p v-else-if="failure" class="mb-4 border-l-2 border-alarm pl-4 text-sm" role="alert">
        {{ failure }}
      </p>
      <UButton type="submit" block :loading="sending" :disabled="!online" :label="sending ? 'Writing your order' : 'Send order on WhatsApp'" />
      <p class="mt-3 text-sm text-ash" aria-live="polite">
        {{ slow
          ? 'Your connection is slow. Still sending, keep this page open.'
          : 'WhatsApp opens with your order written out. We reply with the delivery fee and lead time, and you pay after that.' }}
      </p>
    </div>
  </form>
</template>
