import { definePwaConfig } from '@vite-pwa/nuxt/config'

const day = 60 * 60 * 24

/** Read by @vite-pwa/nuxt. Orders are never cached: only the routes listed here are, and /api/orders is not one of them. */
export default definePwaConfig({
  registerType: 'autoUpdate',
  manifest: {
    id: '/',
    name: 'Jizzete',
    short_name: 'Jizzete',
    description: 'Sculptural lamps, made to order.',
    lang: 'en-NG',
    start_url: '/',
    display: 'standalone',
    background_color: '#1d1110',
    theme_color: '#1d1110',
    icons: [
      { src: '/icons/icon-192.png', sizes: '192x192', type: 'image/png' },
      { src: '/icons/icon-512.png', sizes: '512x512', type: 'image/png' },
      { src: '/icons/maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
    ],
  },
  generateSW: {
    globPatterns: ['offline.html', 'icons/mark.svg', 'fonts/brygada-1918.woff2', 'fonts/commissioner.woff2'],
    navigateFallback: null,
    runtimeCaching: [
      {
        urlPattern: ({ request }) => request.mode === 'navigate',
        handler: 'NetworkFirst',
        options: {
          cacheName: 'pages',
          expiration: { maxEntries: 30, maxAgeSeconds: 7 * day },
          precacheFallback: { fallbackURL: '/offline' },
        },
      },
      {
        urlPattern: ({ url, sameOrigin }) => sameOrigin && /^\/(api\/products|lamps\/.*_payload)/.test(url.pathname),
        handler: 'NetworkFirst',
        options: { cacheName: 'products', networkTimeoutSeconds: 8, expiration: { maxEntries: 40, maxAgeSeconds: 7 * day } },
      },
      {
        urlPattern: ({ url, sameOrigin }) => sameOrigin && url.pathname.startsWith('/_nuxt/'),
        handler: 'CacheFirst',
        options: { cacheName: 'code', expiration: { maxEntries: 120, maxAgeSeconds: 60 * day } },
      },
      {
        urlPattern: ({ url, sameOrigin }) => sameOrigin && url.pathname.endsWith('.avif'),
        handler: 'CacheFirst',
        options: { cacheName: 'renders', expiration: { maxEntries: 150, maxAgeSeconds: 60 * day } },
      },
    ],
  },
})
