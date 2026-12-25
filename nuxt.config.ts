import { existsSync, readdirSync } from 'node:fs'

// Read by the Workers cache in front of the Worker and removed before the response leaves it.
const edgeCached = {
  headers: { 'cloudflare-cdn-cache-control': 'public, max-age=60, stale-while-revalidate=600' },
}

export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  modules: ['@nuxt/ui', '@vite-pwa/nuxt'],
  css: ['~/assets/css/main.css'],
  components: [{ path: '~/components', pathPrefix: false }],

  app: {
    head: {
      htmlAttrs: { lang: 'en-NG' },
      viewport: 'width=device-width, initial-scale=1, viewport-fit=cover',
      titleTemplate: '%s | Jizzete',
      meta: [
        { name: 'theme-color', content: '#1d1110' },
        { name: 'format-detection', content: 'telephone=no' },
      ],
      link: [
        { rel: 'manifest', href: '/manifest.webmanifest' },
        { rel: 'icon', href: '/icons/mark.svg', type: 'image/svg+xml' },
        { rel: 'icon', href: '/icons/favicon-48.png', sizes: '48x48' },
        { rel: 'apple-touch-icon', href: '/icons/apple-touch-icon.png' },
        { rel: 'preload', href: '/fonts/brygada-1918.woff2', as: 'font', type: 'font/woff2', crossorigin: '' },
        { rel: 'preload', href: '/fonts/commissioner.woff2', as: 'font', type: 'font/woff2', crossorigin: '' },
      ],
    },
  },

  // Every look comes from app.config.ts, so Nuxt UI ships structure and behaviour only.
  ui: {
    fonts: false,
    colorMode: false,
    theme: { unstyled: true, colors: ['primary'] },
    experimental: { componentDetection: true },
  },

  icon: {
    provider: 'none',
    customCollections: [{ prefix: 'jz', dir: './app/assets/icons' }],
    clientBundle: { scan: true },
  },

  runtimeConfig: {
    public: {
      whatsappNumber: '+2349059952426',
      /** Canonical origin, e.g. https://example.com. Empty means the domain being visited. */
      siteUrl: '',
      /** Files in public/ar at build time; see app/utils/ar.ts */
      arModels: existsSync('public/ar') ? readdirSync('public/ar') : [],
    },
  },

  nitro: {
    preset: 'cloudflare_module',
    cloudflare: { deployConfig: true, nodeCompat: true },
    // Optional native driver that pg only loads on request; the Worker bundle needs a target for it.
    alias: { 'pg-native': 'unenv/mock/empty' },
  },

  routeRules: {
    '/**': {
      headers: {
        'strict-transport-security': 'max-age=31536000; includeSubDomains',
        'x-content-type-options': 'nosniff',
        'x-frame-options': 'DENY',
        'referrer-policy': 'strict-origin-when-cross-origin',
        'permissions-policy': 'camera=(), microphone=(), geolocation=()',
      },
    },
    '/': edgeCached,
    '/lamps/**': edgeCached,
    '/lamps/*.avif': { headers: { 'cache-control': 'public, max-age=86400, stale-while-revalidate=2592000' } },
    // Without a rule the edge keeps these for hours, and the bag would show old prices.
    '/bag': edgeCached,
    '/studio': edgeCached,
    '/delivery': edgeCached,
    '/api/products/**': edgeCached,
    '/fonts/**': { headers: { 'cache-control': 'public, max-age=86400, stale-while-revalidate=2592000' } },
    '/api/orders': { headers: { 'cache-control': 'no-store' } },
  },
})
