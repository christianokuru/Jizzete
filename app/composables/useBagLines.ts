/** The bag joined with live names and prices. The server still prices the order itself. */
export function useBagLines() {
  const { bag } = useBag()
  const { data: products, error, refresh } = useProducts()

  const lines = computed(() => bag.value.items.map((item) => {
    const product = products.value.find(({ slug }) => slug === item.slug)
    const problem = product?.available ? undefined : product ? `${product.name} is sold out. Remove it to continue.` : 'We no longer sell this lamp. Remove it to continue.'
    return { ...item, product, problem }
  }))
  const total = computed(() => lines.value.reduce((sum, { product, problem, quantity }) => sum + (product && !problem ? product.price * quantity : 0), 0))

  return { lines, total, products, error, refresh }
}
