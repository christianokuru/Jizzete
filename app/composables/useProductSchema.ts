import type { Product } from '#shared/types/product'

/** Product structured data, which lets Google show the price in naira. */
export function useProductSchema(product: Ref<Product>) {
  const siteUrl = useSiteUrl()
  const schema = computed(() => ({
    '@context': 'https://schema.org',
    '@type': 'Product',
    'name': product.value.name,
    'description': product.value.description,
    'image': siteUrl(`/lamps/${product.value.slug}-share.jpg`),
    'material': product.value.materials,
    'brand': { '@type': 'Brand', 'name': 'Jizzete' },
    'offers': {
      '@type': 'Offer',
      'url': siteUrl(`/lamps/${product.value.slug}`),
      'price': product.value.price,
      'priceCurrency': 'NGN',
      'availability': `https://schema.org/${product.value.available ? 'MadeToOrder' : 'SoldOut'}`,
    },
  }))
  useHead({ script: [{ type: 'application/ld+json', innerHTML: () => JSON.stringify(schema.value).replaceAll('<', '\\u003c') }] })
}
