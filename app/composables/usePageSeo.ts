import type { MaybeRefOrGetter } from 'vue'

export function useSiteUrl() {
  const { siteUrl } = useRuntimeConfig().public
  const origin = siteUrl || useRequestURL().origin
  return (path: string) => new URL(path, origin).href
}

interface PageSeo {
  title: string
  description: string
  /** Path without query, so filtered lists share one canonical page */
  path: string
  image?: string
}

export function usePageSeo(page: MaybeRefOrGetter<PageSeo>) {
  const siteUrl = useSiteUrl()
  const seo = computed(() => toValue(page))
  const image = computed(() => siteUrl(seo.value.image ?? '/lamps/gele-share.jpg'))

  useHead({ link: [{ rel: 'canonical', href: () => siteUrl(seo.value.path) }] })
  useSeoMeta({
    title: () => seo.value.title,
    description: () => seo.value.description,
    ogTitle: () => seo.value.title,
    ogDescription: () => seo.value.description,
    ogUrl: () => siteUrl(seo.value.path),
    ogType: 'website',
    ogSiteName: 'Jizzete',
    ogLocale: 'en_NG',
    ogImage: image,
    ogImageWidth: 1200,
    ogImageHeight: 630,
    twitterCard: 'summary_large_image',
  })
}
