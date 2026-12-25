const format = new Intl.NumberFormat('en-NG', { maximumFractionDigits: 0 })

export function formatNaira(amount: number) {
  return `₦${format.format(amount)}`
}
