import { products } from '../db/schema'

export default defineEventHandler(async (event) => {
  const db = await useDb(event)
  const lamps = await db.select({ slug: products.slug }).from(products).orderBy(products.sortOrder)
  const origin = useRuntimeConfig(event).public.siteUrl || getRequestURL(event).origin
  const paths = ['/', '/lamps', ...lamps.map(({ slug }) => `/lamps/${slug}`), '/studio', '/delivery']

  setHeader(event, 'content-type', 'application/xml; charset=utf-8')
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${paths.map(path => `<url><loc>${origin}${path}</loc></url>`).join('\n')}\n</urlset>\n`
})
