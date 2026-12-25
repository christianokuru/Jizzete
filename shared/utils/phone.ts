/** Returns a Nigerian mobile number as +234XXXXXXXXXX, or null when it is not one. */
export function normalizePhone(input: string) {
  const digits = input.replace(/[\s().-]/g, '')
  const match = /^(?:\+?234|00234)?0?([789][01]\d{8})$/.exec(digits)
  return match ? `+234${match[1]}` : null
}

/** +2349059952426 as +234 905 995 2426, on one line */
export function formatPhone(phone: string | number) {
  return String(phone).replace(/^\+?(234)(\d{3})(\d{3})(\d{4})$/, '+$1\u00A0$2\u00A0$3\u00A0$4')
}
