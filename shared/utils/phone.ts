export const phoneHint = 'Enter a mobile number like 0803\u00A0123\u00A04567, or start with + and your country code.'

/** Returns a number as +<country><digits>, or null. Without a country code it must be a Nigerian mobile number. */
export function normalizePhone(input: string) {
  const digits = input.replace(/\(0\)|[\s().-]/g, '').replace(/^00/, '+')
  const nigerian = /^(?:\+?234)?0?([789][01]\d{8})$/.exec(digits)
  if (nigerian) return `+234${nigerian[1]}`
  return /^\+(?!234)[1-9]\d{7,14}$/.test(digits) ? digits : null
}

/** +2349059952426 as +234 905 995 2426, on one line */
export function formatPhone(phone: string | number) {
  return String(phone).replace(/^\+?(234)(\d{3})(\d{3})(\d{4})$/, '+$1\u00A0$2\u00A0$3\u00A0$4')
}
