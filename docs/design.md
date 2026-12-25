# Jizzete design direction

Who buys: Lagos homeowners, interior designers and gift buyers on a phone, often from an Instagram link.
What the site must do: make them want one lamp, then get the order into WhatsApp with nothing left to type.

## The idea: a room at dusk
The store is a dark, quiet room and every lamp can be switched on. Each lamp has two renders from one
camera (`off` in daylight, `on` at dusk). A **dimmer** crossfades them. It is the one memorable element,
so nothing else on the page competes with it: no parallax, marquees, counters or scroll reveals.

## Palette (tokens in app/assets/css/main.css, never hard-coded in components)
| token | hex | use |
|---|---|---|
| night | #1d1110 | page: oxblood so dark it reads as a colour, not black |
| ember | #2b1a17 | raised surface, drawer, inputs |
| seam | #4a322b | hairlines and borders |
| bone | #efe4d4 | text and primary buttons |
| ash | #b9a595 | secondary text (AA on night and ember) |
| lit | #f4b765 | only things that are switched on: dimmer, focus ring, active filter |

Each product also has a `wall` hex, the plaster behind it in the render. Its page stage sits on that wall.

## Type
- Display: **Brygada 1918** (400/500, real italics). Large, tight leading, sentence case.
- Text and UI: **Commissioner** (400/500/600). Body 17px, never under 14px, inputs 16px or more.
- Both contain the naira sign and Yoruba/Igbo dotted letters. Fonts are self-hosted and subset with latin-ext.
- No letterspaced all-caps eyebrows above headings, no numbered section labels, no pill tags.

## Layout
- 360px first. Images run edge to edge on mobile and sit in a tight mosaic on desktop with 2px seams
  between them, like a contact sheet, not cards floating in padding.
- Square corners on images. Buttons 2px radius. No shadows, no gradients except the light in the renders.
- Text blocks align left and stay under 60 characters. Asymmetry over centring.
- Header: wordmark, Lamps, Studio, bag. Sticky buy bar on mobile product pages, above the safe area.

## Voice
Plain, calm, specific. Say what the lamp does to a room. No "elevate", "curated", "timeless", "crafted with
passion", no em dashes. Never invent reviews, scarcity, awards, customer counts or delivery promises.

## Honesty rules
- Images are 3D renders of our designs. Every lamp is made to order. Say both once, clearly, near the price.
- Delivery fee and lead time are confirmed on WhatsApp before anyone pays. Say that before checkout.

## Speed budget
LCP under 2.5s on a mid-range Android on slow 4G, CLS under 0.05, first-load JS under 170KB gzip.
Below-the-fold images lazy, the `on` image of a lamp loads after its `off` image, hero is preloaded.
