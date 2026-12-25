const inlineScripts = /<script(?![^>]*\ssrc=)([^>]*)>([\s\S]*?)<\/script>/g

async function inlineScriptHashes(html: string) {
  const executable = [...html.matchAll(inlineScripts)].filter(([, attributes]) => !/type="application\/(ld\+)?json"/.test(attributes!))
  const sources = new Set(executable.map(([, , code]) => code!))
  return Promise.all([...sources].map(async (code) => {
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(code))
    return `'sha256-${Buffer.from(digest).toString('base64')}'`
  }))
}

/** Hashes rather than nonces: pages are cached at the edge, and a cached nonce protects nothing. */
export default defineNitroPlugin((nitro) => {
  nitro.hooks.hook('render:response', async (response, { event }) => {
    delete response.headers?.['x-powered-by']
    removeResponseHeader(event, 'x-powered-by')

    if (import.meta.dev || typeof response.body !== 'string') return
    setResponseHeader(event, 'content-security-policy', [
      `default-src 'self'`,
      `script-src 'self' ${(await inlineScriptHashes(response.body)).join(' ')}`,
      `style-src 'self' 'unsafe-inline'`,
      `img-src 'self' data: blob:`,
      `object-src 'none'`,
      `base-uri 'none'`,
      `form-action 'self'`,
      `frame-ancestors 'none'`,
    ].join('; '))
  })

  // Route rules mark whole paths as cacheable; a failure on one of them must not be kept.
  nitro.hooks.hook('error', (_error, { event }) => {
    if (event && !event.handled) removeResponseHeader(event, 'cloudflare-cdn-cache-control')
  })
})
