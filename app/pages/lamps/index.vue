<script setup lang="ts">
import { productTypes, type ProductType } from '#shared/types/product'

const products = await loadProducts()
const route = useRoute()

const typeLabels: Record<ProductType, string> = { table: 'Table', floor: 'Floor', pendant: 'Pendant', wall: 'Wall' }
const sorts = [
  { value: undefined, label: 'Featured' },
  { value: 'price', label: 'Lowest price' },
  { value: '-price', label: 'Highest price' },
]

const type = computed(() => productTypes.find(type => type === route.query.type))
const sort = computed(() => sorts.find(({ value }) => value === route.query.sort)?.value)

const shown = computed(() => {
  const matches = products.value.filter(product => !type.value || product.type === type.value)
  if (!sort.value) return matches
  const direction = sort.value === 'price' ? 1 : -1
  return matches.sort((a, b) => (a.price - b.price) * direction)
})
const count = (type: ProductType) => products.value.filter(product => product.type === type).length

/** The whole room starts lit; the daylight pictures load only when someone reaches for the dimmer. */
const { level, manual, glideMs } = useDimmer(100)
const daylightWanted = ref(false)

usePageSeo(() => ({
  title: type.value ? `${typeLabels[type.value]} lamps` : 'All lamps',
  description: 'Every Jizzete lamp with its price in naira. Table, floor, pendant and wall lamps, each made to order.',
  path: type.value ? `/lamps?type=${type.value}` : '/lamps',
}))
</script>

<template>
  <div>
    <div class="px-gutter pt-8 pb-14 md:pt-14">
      <h1 class="text-display">
        {{ type ? `${typeLabels[type]} lamps` : 'Lamps' }}
      </h1>
      <div class="mt-6 flex flex-col gap-x-10 gap-y-1 md:mt-10 md:flex-row md:justify-between">
        <nav class="-mx-2.5 flex flex-wrap" aria-label="Filter by type">
          <FilterLink :to="{ query: { sort } }" :active="!type">
            All
          </FilterLink>
          <FilterLink v-for="option in productTypes" :key="option" :to="{ query: { type: option, sort } }" :active="type === option">
            {{ typeLabels[option] }} <span class="hidden text-xs text-ash sm:inline">{{ count(option) }}</span>
          </FilterLink>
        </nav>
        <nav class="-mx-2.5 flex flex-wrap" aria-label="Sort">
          <FilterLink v-for="option in sorts" :key="option.label" :to="{ query: { type, sort: option.value } }" :active="sort === option.value">
            {{ option.label }}
          </FilterLink>
        </nav>
      </div>
    </div>

    <template v-if="shown.length">
      <LampDimmer v-model="manual" :glide-ms label="Dim every lamp" @pointerenter="daylightWanted = true" @focusin="daylightWanted = true" />
      <h2 class="sr-only">
        {{ shown.length }} {{ shown.length === 1 ? 'lamp' : 'lamps' }}
      </h2>
      <ul class="mt-3 grid grid-cols-2 gap-x-0.5 md:grid-cols-3 xl:grid-cols-4">
        <LampTile
          v-for="(product, index) in shown"
          :key="product.slug"
          :product
          :eager="index < 4"
          :daylight="1 - level / 100"
          :daylight-wanted
          sizes="(min-width: 1280px) 25vw, (min-width: 768px) 33vw, 50vw"
        />
      </ul>
    </template>
    <div v-else class="border-t border-seam px-gutter py-16">
      <p class="max-w-md font-display text-title">
        We have no {{ type ? typeLabels[type].toLowerCase() : '' }} lamps to show right now.
      </p>
      <p class="mt-4 max-w-md text-ash">
        The studio can still make one for you.
      </p>
      <div class="mt-7 flex flex-wrap gap-3">
        <UButton v-if="type" to="/lamps" label="See every lamp" />
        <UButton to="/studio" variant="outline" label="Ask the studio" />
      </div>
    </div>
  </div>
</template>
