<script setup lang="ts">
import { formatNaira } from '#shared/utils/money'

const whatsapp = useWhatsapp()

const answers = [
  { question: 'How do I order?', text: 'Put your lamps in the bag, tell us who you are and where they are going, and send. WhatsApp opens with the order already written, with a reference that starts with JZ. Press send there and we take it from that message.' },
  { question: 'What does delivery cost?', text: `In Lagos, ${formatNaira(lagosDelivery.standard)} for the whole order. With a floor lamp it is ${formatNaira(lagosDelivery.floor)}, and we carry it in and set it up. Anywhere else in Nigeria or abroad, we quote you on WhatsApp before you pay.` },
  { question: 'How long does a lamp take?', text: `Every lamp is made after you order it. Table, wall and hanging lamps take ${leadTime('table')}, and floor lamps take ${leadTime('floor')}. If you need it by a date, put the date in the note.` },
  { question: 'How do I pay?', text: 'Half when we start making your lamp, and half when it is ready to leave us. Pay by bank transfer, or by card with a link we send you on WhatsApp. Nothing is charged on this website.' },
  { question: 'I am abroad. Can I send one home?', text: 'Yes. Order with your own number and country code, and give us the address in Nigeria. Pay by card, and we send you a picture of the lamp lit before it goes out.' },
  { question: 'What if it arrives damaged?', text: 'Send us a picture on WhatsApp within 48 hours. We repair or replace the lamp and cover the transport both ways.' },
  { question: 'Can I return it?', text: 'Yes, within 7 days of delivery, unused and in its box. We refund the lamp but not the delivery. Lamps made in a size or finish you asked for cannot come back unless they are faulty.' },
  { question: 'Do bulbs and dimmers come with it?', text: 'Yes, both. Every lamp arrives with its bulb or built-in light and a dimmer, so it works the evening it arrives.' },
  { question: 'Are the pictures real?', text: 'They are 3D renders of our own designs, not photographs. The size on each page is the size of the lamp.' },
]

usePageSeo({
  title: 'Delivery, payment and returns',
  description: 'Delivery fees, how long a lamp takes to make, how to pay, and what happens if something goes wrong.',
  path: '/delivery',
})
</script>

<template>
  <div class="px-gutter pt-8 pb-20 md:pt-14 md:pb-28">
    <h1 class="max-w-2xl text-display">
      We agree everything, then you pay
    </h1>
    <dl class="mt-10 md:mt-16">
      <div v-for="{ question, text } in answers" :key="question" class="grid gap-x-12 gap-y-2 border-t border-seam py-6 last:border-b md:grid-cols-12 md:py-8">
        <dt class="font-display text-name md:col-span-5">
          {{ question }}
        </dt>
        <dd class="max-w-[34rem] text-ash md:col-span-7">
          {{ text }}
        </dd>
      </div>
    </dl>
    <UButton :to="whatsapp('Hello Jizzete, I have a question about delivery to: ')" external class="mt-10" label="Ask us on WhatsApp" />
  </div>
</template>
