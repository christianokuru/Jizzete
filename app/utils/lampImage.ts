import manifest from '~/assets/lamps.json'

type View = 'main' | 'detail' | 'room' | 'hero' | 'hero-wide' | 'wide'
export type LampView = `${View}-${'on' | 'off'}`

const versions: Record<string, Partial<Record<LampView, string>>> = manifest
const portrait = [360, 640, 1080]
const wide: Partial<Record<LampView, number[]>> = {
  'hero-wide-on': [640, 1080, 1920],
  'hero-wide-off': [640, 1080, 1920],
  'wide-on': [1080, 1920, 2880],
}

/** Null until scripts/images.mjs has produced the render; callers show the bare wall instead. */
export function lampImage(slug: string, view: LampView) {
  const version = versions[slug]?.[view]
  if (!version) return null
  const url = (width: number) => `/lamps/${slug}-${view}-${width}.avif?v=${version}`
  return {
    src: url(1080),
    srcset: (wide[view] ?? portrait).map(width => `${url(width)} ${width}w`).join(', '),
  }
}
