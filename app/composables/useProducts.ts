import type { Product } from '#shared/types/product'

/** The whole collection is twelve small rows, so one cached request serves every page. */
export function useProducts() {
  return useFetch<Product[]>('/api/products', {
    key: 'products',
    default: () => [],
    getCachedData: (key, nuxtApp) => nuxtApp.payload.data[key] ?? nuxtApp.static.data[key],
  })
}

/** For pages that are nothing without products: failing keeps an empty page out of the edge cache. */
export async function loadProducts() {
  const { data, error } = await useProducts()
  if (error.value) {
    throw createError({ statusCode: 503, message: 'We could not load the lamps.', fatal: true })
  }
  return data
}
