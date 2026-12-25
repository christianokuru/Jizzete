<script setup lang="ts">
const whatsapp = useWhatsapp()

const answers = [
  { question: 'How do I order?', text: 'Put your lamps in the bag, add your name, phone number and area, and send. WhatsApp opens with the order already written, with a reference that starts with JZ. Press send there and we take it from that message.' },
  { question: 'What does delivery cost?', text: 'It depends on the lamp and where it is going. We tell you the fee on WhatsApp before you pay, so there is nothing to discover later.' },
  { question: 'How long does a lamp take?', text: 'Every lamp is made after you order it. We give you the lead time for your lamp in the same conversation, before you pay. If you need it by a date, put the date in the note.' },
  { question: 'When do I pay?', text: 'After we have agreed the lamp, the delivery fee and the lead time. Nothing is charged on this website.' },
  { question: 'Can I return it?', text: 'We confirm the return terms for your order on WhatsApp before you pay. Ask there if anything is unclear.' },
  { question: 'Are the pictures real?', text: 'They are 3D renders of our own designs, not photographs. The size on each page is the size of the lamp.' },
]

usePageSeo({
  title: 'Delivery and payment',
  description: 'How ordering a Jizzete lamp works: order here, agree the delivery fee and lead time on WhatsApp, then pay.',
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
