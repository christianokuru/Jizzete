import type { OrderRequest, OrderResponse } from '#shared/types/order'

type BagItem = OrderRequest['items'][number]
interface Bag {
  items: BagItem[]
  customer: { name: string, phone: string, area: string, note: string }
  /** The last order sent. `body` tells a retry (same id) from a changed order (new id). */
  order?: { id: string, body: string } & Partial<OrderResponse>
}

export const maxQuantity = 20
const storageKey = 'jizzete-bag'
const emptyBag = (): Bag => ({ items: [], customer: { name: '', phone: '', area: '', note: '' } })

export function useBag() {
  const bag = useState('bag', emptyBag)
  /** False on the server and until the saved bag is read, so markup always matches on hydration */
  const ready = useState('bag-ready', () => false)
  const open = useState('bag-open', () => false)

  const count = computed(() => bag.value.items.reduce((sum, item) => sum + item.quantity, 0))

  function restore() {
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey) ?? 'null')
      if (Array.isArray(saved?.items)) bag.value = { ...emptyBag(), ...saved }
    }
    catch { /* Storage is blocked or damaged: start with an empty bag. */ }
    ready.value = true
  }

  function save() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(bag.value))
    }
    catch { /* The bag still works for this visit. */ }
  }

  function setQuantity(slug: string, quantity: number) {
    const item = bag.value.items.find(item => item.slug === slug)
    if (item) item.quantity = Math.min(maxQuantity, Math.max(1, quantity))
  }

  function add(slug: string, quantity = 1) {
    const item = bag.value.items.find(item => item.slug === slug)
    if (item) setQuantity(slug, item.quantity + quantity)
    else bag.value.items.push({ slug, quantity })
    open.value = true
  }

  function addAll(slugs: string[]) {
    slugs.forEach(slug => add(slug))
  }

  function remove(slug: string) {
    bag.value.items = bag.value.items.filter(item => item.slug !== slug)
  }

  function clear() {
    bag.value = emptyBag()
  }

  return { bag, ready, open, count, restore, save, storageKey, add, addAll, setQuantity, remove, clear }
}
