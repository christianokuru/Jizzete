/** Returns a Nigerian mobile number as +234XXXXXXXXXX, or null when it is not one. */
export function normalizePhone(input: string) {
  const digits = input.replace(/[\s().-]/g, '')
  const match = /^(?:\+?234|00234)?0?([789][01]\d{8})$/.exec(digits)
  return match ? `+234${match[1]}` : null
}
