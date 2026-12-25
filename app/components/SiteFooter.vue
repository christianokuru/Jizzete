<script setup lang="ts">
import { formatPhone } from '#shared/utils/phone'

const question = useWhatsapp()('Hello Jizzete, I have a question.')
const phone = formatPhone(useRuntimeConfig().public.whatsappNumber)
</script>

<template>
  <footer class="border-t border-seam px-gutter pt-10 pb-[max(2.5rem,env(safe-area-inset-bottom))] text-sm text-ash">
    <div class="flex flex-col gap-8 md:flex-row md:items-end md:justify-between">
      <div>
        <p class="max-w-sm text-pretty">
          <span class="text-bone">Concept store.</span> Jizzete is a design project. The lamps are our own designs, shown as 3D renders, and are not on sale yet.
        </p>
        <a :href="question" class="mt-2 inline-flex min-h-11 items-center text-bone text-link">WhatsApp {{ phone }}</a>
      </div>
      <nav class="-mx-3 flex shrink-0 flex-wrap text-base text-bone" aria-label="Footer">
        <NuxtLink to="/lamps" class="footer-link">Lamps</NuxtLink>
        <NuxtLink to="/studio" class="footer-link">Studio</NuxtLink>
        <NuxtLink to="/delivery" class="footer-link">Delivery</NuxtLink>
      </nav>
    </div>
  </footer>
</template>

<style scoped>
@reference "~/assets/css/main.css";

.footer-link {
  @apply flex h-11 items-center px-3 hover:text-lit;
}
</style>
