/**
 * The one place that decides whether "See it in your room" shows.
 * Put public/ar/<slug>.usdz (iPhone) and public/ar/<slug>.glb (Android) in place and rebuild:
 * nuxt.config.ts lists the folder into `arModels`, so a missing model never shows a dead link.
 */
export function arLink(slug: string, title: string) {
  const { arModels } = useRuntimeConfig().public as { arModels: string[] }
  const usdz = `${slug}.usdz`
  const glb = `${slug}.glb`

  if (document.createElement('a').relList.supports('ar') && arModels.includes(usdz)) {
    return { href: `/ar/${usdz}#allowsContentScaling=0`, rel: 'ar' }
  }
  if (/Android/.test(navigator.userAgent) && arModels.includes(glb)) {
    const query = new URLSearchParams({ file: new URL(`/ar/${glb}`, location.href).href, mode: 'ar_preferred', resizable: 'false', title })
    const intent = `scheme=https;package=com.google.android.googlequicksearchbox;action=android.intent.action.VIEW;S.browser_fallback_url=${encodeURIComponent(location.href)};end;`
    return { href: `intent://arvr.google.com/scene-viewer/1.0?${query}#Intent;${intent}`, rel: undefined }
  }
  return null
}
