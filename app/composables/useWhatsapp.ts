import { whatsappUrl } from '#shared/utils/whatsapp'

/** Returns a link that opens our WhatsApp chat with the message already typed. */
export function useWhatsapp() {
  const { whatsappNumber } = useRuntimeConfig().public
  return (message: string) => whatsappUrl(whatsappNumber, message)
}
