// Turns the studio renders into site images. Run `node scripts/images.mjs` after rendering.
// Finals win over drafts. app/assets/lamps.json records what exists, so the site never asks for a missing file.
import { createHash } from 'node:crypto'
import { existsSync } from 'node:fs'
import { mkdir, readdir, readFile, writeFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import sharp from 'sharp'

const root = fileURLToPath(new URL('..', import.meta.url))
const output = `${root}public/lamps`
const manifestPath = `${root}app/assets/lamps.json`

/** The lamp on the home page. Until studio renders its landscape view, one is made from its main view. */
const heroSlug = 'zuri'
const portrait = [360, 640, 1080]
const landscape = [640, 1080, 1920]
/** The room with every lamp in it, from studio/render_family.py */
const panorama = [1080, 1920, 2880]
// 10-bit keeps the dark plaster gradients free of banding.
const avif = { quality: 74, bitdepth: 10, chromaSubsampling: '4:4:4', effort: 5 }
const hash = data => createHash('sha256').update(data).update(JSON.stringify([avif, portrait, landscape])).digest('hex').slice(0, 8)

async function findRenders() {
  const renders = new Map()
  for (const folder of ['draft', 'final']) {
    const files = await readdir(`${root}studio/.out/${folder}`).catch(() => [])
    for (const file of files) {
      const [, slug, view] = /^([a-z0-9]+)-(.+-(?:on|off))\.png$/.exec(file) ?? []
      if (slug) renders.set(`${slug}-${view}`, { slug, view, path: `${root}studio/.out/${folder}/${file}` })
    }
  }
  return renders
}

/** Widens a portrait render by stretching the bare plaster at its edges; `offset` is the share of new space on the left. */
async function widen(input, ratio, offset) {
  // Bloom darkens the outermost pixels, which would show as a line where the plaster is joined.
  const trimmed = await sharp(input).metadata().then(({ width, height }) => sharp(input).extract({ left: 6, top: 6, width: width - 12, height: height - 12 }).toBuffer())
  const { width, height } = await sharp(trimmed).metadata()
  const extra = Math.max(0, Math.round(height * ratio) - width)
  const left = Math.round(extra * offset)
  const strip = Math.round(width * 0.24)
  const stretch = (from, to) => sharp(trimmed)
    .extract({ left: from, top: 0, width: strip, height })
    .flop()
    .resize(to, height, { fit: 'fill', kernel: 'cubic' })
    .toBuffer()
  return sharp({ create: { width: width + extra, height, channels: 3, background: '#000' } })
    .composite([
      { input: await stretch(0, left), left: 0, top: 0 },
      { input: trimmed, left, top: 0 },
      { input: await stretch(width - strip, extra - left), left: left + width, top: 0 },
    ])
    .png()
    .toBuffer()
}

async function writeWidths(source, name, widths) {
  for (const width of widths) {
    await sharp(source).resize(width).avif(avif).toFile(`${output}/${name}-${width}.avif`)
  }
}

async function build({ slug, view, path }, source) {
  await writeWidths(source, `${slug}-${view}`, view === 'wide-on' ? panorama : view.startsWith('hero-wide') ? landscape : portrait)
  if (view === 'main-on') {
    // WhatsApp, Instagram and Facebook previews do not read AVIF.
    await sharp(await widen(path, 1200 / 630, 0.5)).resize(1200, 630).jpeg({ quality: 82, mozjpeg: true }).toFile(`${output}/${slug}-share.jpg`)
  }
}

async function buildLandscapeStandIn({ slug, view, path }, renders) {
  const wide = view.replace('main', 'hero-wide')
  if (slug !== heroSlug || wide === view || renders.has(`${slug}-${wide}`)) return {}
  await writeWidths(await widen(path, 2, 0.66), `${slug}-${wide}`, landscape)
  return { [wide]: hash(await readFile(path)) }
}

const manifest = JSON.parse(await readFile(manifestPath, 'utf8').catch(() => '{}'))
const renders = await findRenders()
await mkdir(output, { recursive: true })

for (const [name, render] of [...renders].sort()) {
  const source = await readFile(render.path)
  const version = hash(source)
  if (manifest[render.slug]?.[render.view] === version && existsSync(`${output}/${name}-1080.avif`)) continue
  await build(render, source)
  const standIn = await buildLandscapeStandIn(render, renders)
  manifest[render.slug] = { ...manifest[render.slug], ...standIn, [render.view]: version }
  await writeFile(manifestPath, `${JSON.stringify(manifest, null, 2)}\n`)
  console.log(name)
}
