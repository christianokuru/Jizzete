import manifest from '~/assets/lamps.json'

type View = 'main' | 'detail' | 'room' | 'hero' | 'hero-wide'
export type LampView = `${View}-${'on' | 'off'}`

const versions: Record<string, Partial<Record<LampView, string>>> = manifest
const widths = { portrait: [360, 640, 1080], landscape: [640, 1080, 1920] }

/** Null until scripts/images.mjs has produced the render; callers show the bare wall instead. */
export function lampImage(slug: string, view: LampView) {
  const version = versions[slug]?.[view]
  if (!version) return null
  const url = (width: number) => `/lamps/${slug}-${view}-${width}.avif?v=${version}`
  const available = widths[view.startsWith('hero-wide') ? 'landscape' : 'portrait']
  return {
    src: url(1080),
    srcset: available.map(width => `${url(width)} ${width}w`).join(', '),
  }
}
