<script setup lang="ts">
const { data: products } = await useProducts()
const picture = computed(() => products.value.find(({ slug }) => slug === 'ondine'))
const whatsapp = useWhatsapp()

/** Product pages link here with the lamp already chosen. */
const { lamp } = useRoute().query
const chosen = products.value.find(({ slug }) => slug === lamp)?.name ?? ''
const brief = reactive({ purpose: 'A room in my home', lamp: chosen, quantity: 1, change: '' })
const purposes = ['A room in my home', 'A client’s project', 'A hotel or restaurant', 'A gift']

const message = computed(() => [
  'Hello Jizzete, I would like to talk to the studio.',
  `It is for: ${brief.purpose}`,
  `Lamp: ${brief.lamp || 'not decided yet'}`,
  `How many: ${brief.quantity >= 1 ? brief.quantity : 'not decided yet'}`,
  ...(brief.change.trim() ? [`Changes: ${brief.change.trim()}`] : []),
].join('\n'))

usePageSeo({
  title: 'Studio, commissions and trade',
  description: 'Another size, another finish, or forty of the same lamp. For homes, interior designers, hotels and gifts, arranged on WhatsApp.',
  path: '/studio',
})
</script>

<template>
  <div class="px-gutter pt-8 pb-20 md:pt-14 md:pb-28">
    <div class="grid gap-x-16 gap-y-10 lg:grid-cols-2 lg:items-end">
      <div>
        <h1 class="text-display">
          Another size, another finish, or forty the same
        </h1>
        <div class="mt-6 max-w-[34rem] space-y-4 text-ash md:mt-8">
          <p>
            Every lamp here is made to order, so ask us to change one. You might want Luna lower for a room with a low ceiling, Zuri in a darker wood, or the same light at every door of a corridor.
          </p>
          <p>
            Tell us what the room is and what you want it to feel like at night. We answer with what is possible, the price and how long it takes. Nothing is made until you agree.
          </p>
        </div>
      </div>
      <LampImage v-if="picture" class="-mx-gutter aspect-4/3 lg:-mt-14 lg:ml-0 lg:aspect-5/4" :slug="picture.slug" :wall="picture.wall" view="detail-on" :alt="`Close view of ${picture.name}, lit`" sizes="(min-width: 1024px) 50vw, 100vw" eager />
    </div>

    <form class="mt-14 grid items-start gap-x-16 gap-y-10 border-t border-seam pt-8 md:mt-20 lg:grid-cols-[1.2fr_1fr]" @submit.prevent>
      <div class="grid gap-7">
        <fieldset>
          <legend class="text-title font-display">
            What is it for?
          </legend>
          <div class="mt-4 grid sm:grid-cols-2 sm:gap-x-8">
            <label v-for="purpose in purposes" :key="purpose" class="flex min-h-12 cursor-pointer items-center gap-3 border-b border-seam">
              <input v-model="brief.purpose" type="radio" name="purpose" :value="purpose" class="size-5 shrink-0 appearance-none rounded-full inset-ring-2 inset-ring-ash checked:bg-lit checked:inset-ring-lit">
              {{ purpose }}
            </label>
          </div>
        </fieldset>

        <label class="relative block">
          <span class="text-sm font-medium">Which lamp</span>
          <select v-model="brief.lamp" name="lamp" class="mt-1.5 h-13 w-full appearance-none rounded-control bg-ember px-4 text-base inset-ring inset-ring-seam hover:inset-ring-ash">
            <option value="">
              Not decided yet
            </option>
            <option v-for="product in products" :key="product.slug" :value="product.name">
              {{ product.name }}
            </option>
          </select>
          <UIcon name="i-jz-down" class="pointer-events-none absolute right-4 bottom-4 size-5 text-ash" />
        </label>
        <UFormField label="How many" name="quantity">
          <UInput v-model.number="brief.quantity" type="number" inputmode="numeric" min="1" max="999" class="max-w-32" />
        </UFormField>
        <UFormField label="What should change" name="change" hint="Optional">
          <UTextarea v-model="brief.change" :rows="4" maxlength="400" placeholder="Taller, a darker wood, a date it must arrive by" />
        </UFormField>
      </div>

      <div class="lg:sticky lg:top-24">
        <h2 class="text-title">
          Your message
        </h2>
        <p class="mt-4 rounded-control bg-ember p-5 whitespace-pre-line" aria-live="off">{{ message }}</p>
        <UButton :to="whatsapp(message)" external block class="mt-4" label="Open in WhatsApp" />
        <p class="mt-3 text-sm text-ash">
          You can still edit it before you send.
        </p>
      </div>
    </form>
  </div>
</template>
