<script setup lang="ts">
const whatsapp = useWhatsapp()
</script>

<template>
  <footer class="border-t border-seam px-gutter pt-10 pb-[max(2.5rem,env(safe-area-inset-bottom))] text-sm text-ash">
    <div class="flex flex-col gap-8 md:flex-row md:items-end md:justify-between">
      <p class="max-w-sm text-pretty">
        Jizzete makes sculptural lamps to order. The pictures on this site are 3D renders of our own designs.
      </p>
      <nav class="-mx-3 flex shrink-0 flex-wrap text-base text-bone" aria-label="Footer">
        <NuxtLink to="/lamps" class="footer-link">Lamps</NuxtLink>
        <NuxtLink to="/studio" class="footer-link">Studio</NuxtLink>
        <NuxtLink to="/delivery" class="footer-link">Delivery</NuxtLink>
        <a :href="whatsapp('Hello Jizzete, I have a question.')" class="footer-link">WhatsApp</a>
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
