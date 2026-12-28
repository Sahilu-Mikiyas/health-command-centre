/**
 * City line drawings, in an architect's hand: corners overshoot a little and one
 * side of each building is shaded with hatching. Everything is generic on purpose.
 * These are drawings of "a city", never a picture of a real building.
 *
 * Each building is one group, so the page can draw them in one after another.
 */

export interface Stroke {
  d: string
  /** Longest single line in this path: used to animate the pen stroke. */
  len: number
  w: number
}
export interface Group {
  strokes: Stroke[]
  fill: string
  delay: number
}
export interface Scene {
  w: number
  h: number
  groups: Group[]
}

function seeded(seed: number) {
  let a = seed >>> 0
  return () => {
    a |= 0
    a = (a + 0x6d2b79f5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

const r1 = (n: number) => Math.round(n * 10) / 10

class Pen {
  private byWeight = new Map<number, { d: string[]; len: number }>()
  private fills: string[] = []
  readonly rnd: () => number
  /** Scale for line weights and small details. 1 = the 1080-wide portrait. */
  readonly k: number

  constructor(rnd: () => number, k: number) {
    this.rnd = rnd
    this.k = k
  }

  private add(w: number, d: string, len: number) {
    const key = r1(w * this.k)
    const entry = this.byWeight.get(key) ?? { d: [], len: 0 }
    entry.d.push(d)
    entry.len = Math.max(entry.len, len)
    this.byWeight.set(key, entry)
  }

  line(x1: number, y1: number, x2: number, y2: number, w = 4.4, over = 0) {
    if (over) {
      const d = Math.hypot(x2 - x1, y2 - y1) || 1
      const ux = (x2 - x1) / d
      const uy = (y2 - y1) / d
      const a = over * this.k * (0.5 + this.rnd() * 0.8)
      const b = over * this.k * (0.5 + this.rnd() * 0.8)
      x1 -= ux * a
      y1 -= uy * a
      x2 += ux * b
      y2 += uy * b
    }
    this.add(w, `M${r1(x1)} ${r1(y1)}L${r1(x2)} ${r1(y2)}`, Math.hypot(x2 - x1, y2 - y1))
  }

  /** Rectangle from the top-left to the bottom-right corner. */
  box(x0: number, y0: number, x1: number, y1: number, w = 4.4, over = 9, bottom = true) {
    this.line(x0, y1, x0, y0, w, over)
    this.line(x0, y0, x1, y0, w, over)
    this.line(x1, y0, x1, y1, w, over)
    if (bottom) this.line(x0, y1, x1, y1, w, over)
  }

  fill(x0: number, y0: number, x1: number, y1: number) {
    this.fills.push(`M${r1(x0)} ${r1(y0)}H${r1(x1)}V${r1(y1)}H${r1(x0)}Z`)
  }

  circle(cx: number, cy: number, r: number, w = 3.2) {
    this.add(
      w,
      `M${r1(cx - r)} ${r1(cy)}a${r1(r)} ${r1(r)} 0 1 1 ${r1(2 * r)} 0a${r1(r)} ${r1(r)} 0 1 1 ${r1(-2 * r)} 0`,
      2 * Math.PI * r,
    )
  }

  /** Free path with a known rough length. */
  path(d: string, len: number, w = 3.2) {
    this.add(w, d, len)
  }

  /** Diagonal shading, kept inside the rectangle. */
  hatch(x0: number, y0: number, x1: number, y1: number, gap = 12, w = 2.3) {
    const step = gap * this.k * Math.SQRT2
    for (let c = x0 + y0 + step * 0.6; c < x1 + y1; c += step * (0.85 + this.rnd() * 0.3)) {
      const xa = Math.max(x0, c - y1)
      const xb = Math.min(x1, c - y0)
      if (xb - xa > 4 * this.k) this.line(xa, c - xa, xb, c - xb, w)
    }
  }

  windows(x0: number, y0: number, x1: number, y1: number, cols: number, rows: number, lit = 0.2, w = 2.6) {
    const cw = (x1 - x0) / cols
    const rh = (y1 - y0) / rows
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const a = x0 + c * cw + cw * 0.2
        const b = y0 + r * rh + rh * 0.22
        const d = a + cw * 0.6
        const e = b + rh * 0.56
        if (this.rnd() < lit) this.fill(a, b, d, e)
        else this.box(a, b, d, e, w, 0)
      }
    }
  }

  done(delay: number): Group {
    const strokes = [...this.byWeight.entries()].map(([w, v]) => ({ w, d: v.d.join(''), len: Math.ceil(v.len) }))
    return { strokes, fill: this.fills.join(''), delay }
  }
}

// ---------------------------------------------------------------- building kinds
// x0/x1 = left and right edge, top = roof line, g = ground. (y grows downwards.)

type Draw = (p: Pen) => void

const gridTower =
  (x0: number, x1: number, top: number, g: number, cols = 3, rows = 9): Draw =>
  (p) => {
    const side = (x1 - x0) * 0.24
    p.box(x0, top, x1, g, 4.4, 9, false)
    p.windows(x0 + (x1 - x0) * 0.08, top + 16 * p.k, x1 - side - 4 * p.k, g - 30 * p.k, cols, rows)
    p.hatch(x1 - side, top, x1, g)
    p.box(x0 + (x1 - x0) * 0.16, top - 16 * p.k, x0 + (x1 - x0) * 0.46, top, 3.4, 5, false)
  }

const finTower =
  (x0: number, x1: number, top: number, g: number): Draw =>
  (p) => {
    const side = (x1 - x0) * 0.24
    const mid = (x0 + x1) / 2
    p.box(x0, top, x1, g, 4.4, 9, false)
    for (let i = 1; i <= 4; i++) {
      const fx = x0 + (i * (x1 - x0 - side)) / 5
      p.line(fx, top + 9 * p.k, fx, g, 2.6)
    }
    for (let fy = top + 34 * p.k; fy < g; fy += 32 * p.k) p.line(x0, fy, x1 - side, fy, 2.3)
    p.hatch(x1 - side, top, x1, g)
    p.box(x0 + (x1 - x0) * 0.16, top - 20 * p.k, x1 - (x1 - x0) * 0.16, top, 3.8, 6, false)
    p.box(x0 + (x1 - x0) * 0.33, top - 34 * p.k, x1 - (x1 - x0) * 0.33, top - 20 * p.k, 3.4, 5, false)
    p.line(mid, top - 34 * p.k, mid, top - 70 * p.k, 3.2)
  }

/** A tower still going up: finished floors below, open frame above. */
const frameTower =
  (x0: number, x1: number, top: number, g: number, doneAt: number): Draw =>
  (p) => {
    const third = (x1 - x0) / 3
    p.box(x0, doneAt, x1, g, 4.4, 9, false)
    p.windows(x0 + 6 * p.k, doneAt + 8 * p.k, x1 - 6 * p.k, g - 30 * p.k, 3, Math.max(2, Math.round((g - doneAt) / (36 * p.k))), 0.16)
    for (let i = 0; i <= 3; i++) p.line(x0 + i * third, doneAt, x0 + i * third, top, 3.8, 8)
    const floor = (doneAt - top) / 4
    for (let i = 1; i <= 4; i++) p.line(x0, doneAt - i * floor, x1, doneAt - i * floor, 3.8, 8)
    p.line(x0, doneAt, x0 + third, doneAt - floor, 2.3)
    p.line(x0 + third, doneAt, x0, doneAt - floor, 2.3)
  }

const crane =
  (x: number, g: number, jib: number, back: number, reach: number): Draw =>
  (p) => {
    const half = 5 * p.k
    p.line(x - half, g, x - half, jib, 3.2)
    p.line(x + half, g, x + half, jib, 3.2)
    let flip = false
    for (let y = jib + 10 * p.k; y < g - 14 * p.k; y += 14 * p.k) {
      p.line(flip ? x - half : x + half, y, flip ? x + half : x - half, y + 14 * p.k, 2.3)
      flip = !flip
    }
    p.line(x - back, jib, x + reach, jib, 4.6, 3)
    p.line(x, jib, x, jib - 28 * p.k, 3.4)
    p.line(x, jib - 28 * p.k, x + reach, jib, 2.4)
    p.line(x, jib - 28 * p.k, x - back, jib, 2.4)
    p.fill(x - back - 3 * p.k, jib, x - back + 16 * p.k, jib + 16 * p.k)
    const hook = x + reach * 0.7
    p.line(hook, jib, hook, jib + 58 * p.k, 2.3)
    p.box(hook - 6 * p.k, jib + 58 * p.k, hook + 6 * p.k, jib + 70 * p.k, 2.8, 0)
  }

const balconyTower =
  (x0: number, x1: number, top: number, g: number): Draw =>
  (p) => {
    const side = (x1 - x0) * 0.26
    p.box(x0, top, x1, g, 4.4, 9, false)
    for (let fy = top + 36 * p.k; fy < g - 10 * p.k; fy += 34 * p.k) {
      p.line(x0 - 5 * p.k, fy, x1 - side, fy, 3.8)
      p.line(x0 - 5 * p.k, fy - 10 * p.k, x1 - side, fy - 10 * p.k, 2.3)
      for (let tx = x0 - 3 * p.k; tx < x1 - side; tx += 11 * p.k) p.line(tx, fy - 10 * p.k, tx, fy, 2.3)
    }
    p.hatch(x1 - side, top, x1, g)
  }

const shopBlock =
  (x0: number, x1: number, top: number, g: number): Draw =>
  (p) => {
    const sign = top + (g - top) * 0.42
    p.box(x0, top, x1, g, 4.4, 9, false)
    p.line(x0, sign, x1, sign, 3.4, 5)
    p.line(x0 - 6 * p.k, sign + 11 * p.k, x1 + 6 * p.k, sign + 11 * p.k, 5)
    const bays = Math.max(2, Math.round((x1 - x0) / (26 * p.k)))
    for (let i = 1; i < bays; i++) p.line(x0 + (i * (x1 - x0)) / bays, sign + 11 * p.k, x0 + (i * (x1 - x0)) / bays, g, 2.8)
    p.windows(x0 + 5 * p.k, top + 7 * p.k, x1 - 5 * p.k, sign - 4 * p.k, bays, 1, 0.3)
  }

const slab =
  (x0: number, x1: number, top: number, g: number): Draw =>
  (p) => {
    p.box(x0, top, x1, g, 4.4, 9, false)
    for (let fy = top + 22 * p.k; fy < g - 26 * p.k; fy += 34 * p.k) p.box(x0 + 8 * p.k, fy, x1 - 8 * p.k, fy + 17 * p.k, 2.6, 0)
    p.box(x0 + 14 * p.k, top - 30 * p.k, x0 + 38 * p.k, top - 12 * p.k, 3.4, 3)
    p.line(x0 + 19 * p.k, top - 12 * p.k, x0 + 19 * p.k, top, 2.6)
    p.line(x0 + 33 * p.k, top - 12 * p.k, x0 + 33 * p.k, top, 2.6)
  }

const tree =
  (x: number, g: number, h: number): Draw =>
  (p) => {
    p.line(x, g, x, g - h * 0.5, 3.2)
    p.line(x, g - h * 0.34, x - h * 0.13, g - h * 0.48, 2.4)
    p.circle(x, g - h * 0.72, h * 0.28, 3.2)
    p.circle(x - h * 0.2, g - h * 0.56, h * 0.17, 2.6)
    p.circle(x + h * 0.21, g - h * 0.58, h * 0.16, 2.6)
  }

const lamp =
  (x: number, g: number, h: number): Draw =>
  (p) => {
    p.line(x, g, x, g - h, 3)
    p.line(x, g - h, x + h * 0.22, g - h, 3)
    p.circle(x + h * 0.22, g - h + h * 0.06, h * 0.05, 2.6)
  }

/** The city minibus taxi, as a simple line drawing. */
const minibus =
  (x: number, g: number, s: number): Draw =>
  (p) => {
    const w = 150 * s
    const h = 62 * s
    const y = g - 14 * s
    p.path(
      `M${r1(x)} ${r1(y)}V${r1(y - h + 16 * s)}Q${r1(x)} ${r1(y - h)} ${r1(x + 18 * s)} ${r1(y - h)}H${r1(x + w - 34 * s)}Q${r1(x + w - 10 * s)} ${r1(y - h)} ${r1(x + w - 4 * s)} ${r1(y - h * 0.5)}L${r1(x + w)} ${r1(y - h * 0.3)}V${r1(y)}Z`,
      w * 2 + h * 2,
      4,
    )
    p.line(x, y - h * 0.5, x + w - 4 * s, y - h * 0.5, 2.6)
    for (const wx of [14, 46, 78]) p.box(x + wx * s, y - h + 9 * s, x + (wx + 25) * s, y - h * 0.5 - 5 * s, 2.6, 0)
    p.path(`M${r1(x + 110 * s)} ${r1(y - h + 9 * s)}H${r1(x + w - 30 * s)}L${r1(x + w - 12 * s)} ${r1(y - h * 0.5 - 5 * s)}H${r1(x + 110 * s)}Z`, 110 * s, 2.6)
    p.circle(x + 32 * s, y, 13 * s, 3.6)
    p.circle(x + w - 34 * s, y, 13 * s, 3.6)
    p.circle(x + 32 * s, y, 4 * s, 2.6)
    p.circle(x + w - 34 * s, y, 4 * s, 2.6)
  }

function scene(w: number, h: number, k: number, seed: number, parts: Draw[], stepMs = 130, startMs = 0): Scene {
  const rnd = seeded(seed)
  const groups = parts.map((draw, i) => {
    const pen = new Pen(rnd, k)
    draw(pen)
    return pen.done(startMs + i * stepMs)
  })
  return { w, h, groups }
}

// ---------------------------------------------------------------- the scenes

/**
 * Behind Intisar in her portrait (1080 x 1080, the size of the photo).
 * Towers stand to her left and right; a mask keeps every line off her.
 */
export const portraitScene = (): Scene => {
  const g = 1100
  return scene(
    1080,
    1080,
    1,
    11,
    [
      balconyTower(34, 150, 520, g),
      gridTower(164, 286, 330, g, 3, 12),
      finTower(296, 372, 250, g),
      frameTower(708, 806, 300, g, 520),
      crane(838, g, 232, 70, 150),
      gridTower(868, 962, 470, g, 2, 10),
      slab(972, 1090, 600, g),
    ],
    150,
    500,
  )
}

/** A long street: used as a divider between sections. */
export const streetScene = (seed = 3): Scene => {
  const g = 232
  const k = 0.62
  return scene(
    1500,
    240,
    k,
    seed,
    [
      (p) => p.line(-20, g, 1520, g, 4.6),
      tree(40, g, 70),
      shopBlock(84, 196, 150, g),
      gridTower(208, 292, 70, g, 3, 7),
      tree(326, g, 82),
      finTower(360, 446, 44, g),
      balconyTower(462, 548, 96, g),
      lamp(578, g, 92),
      frameTower(612, 700, 58, g, 140),
      crane(732, g, 30, 44, 96),
      slab(774, 906, 128, g),
      tree(944, g, 76),
      gridTower(980, 1066, 84, g, 3, 6),
      shopBlock(1080, 1176, 158, g),
      lamp(1204, g, 92),
      finTower(1236, 1318, 62, g),
      balconyTower(1334, 1420, 110, g),
      tree(1462, g, 84),
    ],
    70,
  )
}

/** Small drawings for the project cards. */
export const projectScene = (slug: string): Scene => {
  const g = 236
  const k = 0.6
  switch (slug) {
    case 'piassa': {
      // "Where five roads meet": five roads running out from one circle, with towers behind.
      const cx = 96
      const cy = 172
      const roads: Draw = (p) => {
        p.circle(cx, cy, 20, 3.6)
        p.circle(cx, cy, 7, 2.6)
        for (let i = 0; i < 5; i++) {
          const a = (-90 + i * 72 + 12) * (Math.PI / 180)
          const ox = Math.cos(a)
          const oy = Math.sin(a)
          const nx = -oy * 7
          const ny = ox * 7
          p.line(cx + ox * 24 + nx, cy + oy * 24 + ny, cx + ox * 86 + nx, cy + oy * 86 + ny, 3)
          p.line(cx + ox * 24 - nx, cy + oy * 24 - ny, cx + ox * 86 - nx, cy + oy * 86 - ny, 3)
          p.line(cx + ox * 34, cy + oy * 34, cx + ox * 46, cy + oy * 46, 2.3)
          p.line(cx + ox * 58, cy + oy * 58, cx + ox * 70, cy + oy * 70, 2.3)
        }
      }
      return scene(320, 240, k, 21, [gridTower(196, 250, 60, g, 3, 9), finTower(258, 306, 26, g), roads], 220)
    }
    case 'sebara-babur':
      return scene(
        320,
        240,
        k,
        22,
        [gridTower(28, 92, 108, g, 3, 7), frameTower(104, 176, 44, g, 140), crane(206, g, 22, 40, 86), frameTower(232, 300, 84, g, 160)],
        200,
      )
    case 'bethel': {
      // One tower, ten floors, in three bands (prices change by floor).
      const tower: Draw = (p) => {
        const x0 = 112
        const x1 = 214
        const top = 26
        p.box(x0, top, x1, g, 4.6, 9, false)
        const floor = (g - 8 - top) / 10
        for (let i = 1; i <= 10; i++) {
          const y = top + i * floor
          p.line(x0, y, x1, y, i === 3 || i === 6 ? 4.4 : 2.4)
        }
        p.hatch(x1 - 24, top, x1, g)
        for (const [a, b] of [
          [0, 3],
          [3, 6],
          [6, 10],
        ]) {
          const ya = top + a * floor + 5
          const yb = top + b * floor - 5
          p.line(x0 - 22, ya, x0 - 22, yb, 3)
          p.line(x0 - 22, ya, x0 - 12, ya, 3)
          p.line(x0 - 22, yb, x0 - 12, yb, 3)
        }
      }
      return scene(320, 240, k, 23, [tree(52, g, 78), tower, tree(266, g, 92)], 220)
    }
    default:
      // Coming soon: scaffolding and a crane, nothing more.
      return scene(320, 240, k, 24, [frameTower(96, 190, 52, g, 228), crane(232, g, 26, 44, 78)], 240)
  }
}

/** The minibus on its own, so it can drift along the street. */
export const busScene = (): Scene => scene(170, 96, 1, 5, [minibus(8, 84, 1)], 0)
