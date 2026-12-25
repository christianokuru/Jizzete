/** "H 47 cm, W 24 cm" -> "47 cm" */
export function lampHeight(dimensions: string) {
  return dimensions.match(/^H (\d+) cm/)?.[1]?.concat('\u00A0cm') ?? ''
}
