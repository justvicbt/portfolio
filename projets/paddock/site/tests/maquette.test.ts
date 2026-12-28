import { readdirSync, readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { type Cadre, cadrer, drapeau, meilleurCap, niveau, projeter, socle } from '../src/maquette.ts'

const dossier = new URL('../public/donnees/', import.meta.url)
const courses = readdirSync(dossier).filter((f) => /^\d{4}-/.test(f))
const lire = (f: string) => JSON.parse(readFileSync(new URL(f, dossier), 'utf8'))
const CADRES: [nom: string, cadre: Cadre, haut: number][] = [['ordinateur', { x0: 26, y0: 96, x1: 1356, y1: 498 }, 0.8], ['téléphone', { x0: 28, y0: 60, x1: 362, y1: 392 }, 0.85]]

describe.each(courses)('maquette de %s', (fichier) => {
  const { trace, course } = lire(fichier)
  const s = socle(trace)

  it('ne pose un pont que là où le circuit se croise vraiment', () => {
    expect(s.ponts.length).toBe(course.circuit === 'Suzuka' ? 1 : 0)
  })

  it.each(CADRES)('tient dans le cadre à tous les angles (%s)', (_, cadre, haut) => {
    for (let cap = 0; cap < 6.3; cap += 0.35) {
      const p = projeter(s, { cap, haut }, cadrer(s, { cap, haut }, cadre))
      for (let f = 0; f < 1; f += 0.01) {
        const { x, y } = p.point(f)
        expect(x).toBeGreaterThan(cadre.x0 - 0.5)
        expect(x).toBeLessThan(cadre.x1 + 0.5)
        expect(y).toBeGreaterThan(cadre.y0 - 0.5)
        expect(y).toBeLessThan(cadre.y1 + 0.5)
      }
    }
  })

  it('place une voiture au même endroit du tracé que le plan à plat', () => {
    // Le même tracé à plat, à l'échelle du cadre, chaque segment parcouru à la vitesse moyenne de ses deux bouts.
    const N = trace.length
    const moyenne = trace.reduce((t: number, p: number[]) => t + (p[2] ?? 0), 0) / trace.filter((p: number[]) => p[2] !== null).length
    const etendue = (k: 0 | 1) => Math.max(...trace.map((p: number[]) => p[k])) - Math.min(...trace.map((p: number[]) => p[k]))
    const echelle = 1000 / Math.max(etendue(0), etendue(1))
    const durees = trace.map((p: number[], i: number) => {
      const q = trace[(i + 1) % N]
      return Math.hypot(q[0] - p[0], q[1] - p[1]) / Math.max(((p[2] ?? moyenne) + (q[2] ?? moyenne)) / 2, 30)
    })
    const total = durees.reduce((a: number, b: number) => a + b, 0)
    const plat = (f: number) => {
      let [i, reste] = [0, f * total]
      while (reste > durees[i] && i < N - 1) reste -= durees[i++]
      const [p, q, part] = [trace[i], trace[(i + 1) % N], reste / (durees[i] || 1)]
      return { x: (p[0] + part * (q[0] - p[0])) * echelle, y: (p[1] + part * (q[1] - p[1])) * echelle }
    }
    const vue = { cap: 0, haut: Math.PI / 2 }
    const p = projeter({ ...s, Z: s.Z.map(() => 0) }, vue, cadrer({ ...s, Z: s.Z.map(() => 0) }, vue, { x0: 0, y0: 0, x1: 1000, y1: 1000 }))
    const distances = (point: (f: number) => { x: number; y: number }) => Array.from({ length: 20 }, (_, i) => {
      const [a, b] = [point(i / 20), point(((i + 7) % 20) / 20)]
      return Math.hypot(a.x - b.x, a.y - b.y)
    })
    const [a, b] = [distances(plat), distances(p.point)]
    a.forEach((d, i) => expect(b[i]).toBeCloseTo(d, 3))
  })

  it.each(CADRES)('garde les drapeaux dans la fenêtre (%s)', (_, cadre, haut) => {
    const cap = meilleurCap(s, haut, cadre)
    const p = projeter(s, { cap, haut }, cadrer(s, { cap, haut }, cadre))
    const fenetre = { x0: 0, y0: 0, x1: cadre.x1 + 28, y1: cadre.y1 + 28 }
    for (let f = 0; f < 1; f += 0.01) {
      const d = drapeau(p, f, 122, 110, fenetre)!
      expect(d.gauche).toBeGreaterThanOrEqual(0)
      expect(d.gauche + 110).toBeLessThanOrEqual(fenetre.x1)
      expect(d.tete.y).toBeGreaterThanOrEqual(0)
    }
  })
})

describe('le pont de Suzuka', () => {
  const s = socle(lire('2025-suzuka.json').trace)
  const dessus = s.temps[s.ponts[0]]
  // L'autre passage : le point le plus proche du pont, à plat, ailleurs dans le tour.
  const [p] = s.ponts
  const autre = s.X.map((x, i) => ({ i, d: Math.abs(i - p) < 40 ? Infinity : Math.hypot(x - s.X[p], s.Y[i] - s.Y[p]) })).reduce((a, b) => (b.d < a.d ? b : a)).i
  const vue = (cap: number, haut = 0.8) => projeter(s, { cap, haut }, cadrer(s, { cap, haut }, CADRES[0][1]))

  it('ne redessine que les blocs du croisement', () => {
    expect(s.blocsPont.size).toBeGreaterThan(1)
    expect(s.blocsPont.size / vue(0).blocs.length).toBeLessThan(0.12)
    expect(vue(0.6).blocs.filter((b) => b.pont).length).toBe(s.blocsPont.size)
  })
  it('sait qui roule dessus et qui passe dessous, à tous les angles', () => {
    for (let cap = 0; cap < 6.3; cap += 0.2) expect([vue(cap).etage(dessus), vue(cap).etage(s.temps[autre])], String(cap)).toEqual(['pont', 'dessous'])
  })
  it("met devant ce qui est sorti du côté de l'œil, et derrière ce qui est de l'autre", () => {
    const cotes = (cap: number) => [autre - 12, autre + 12].map((i) => vue(cap).etage(s.temps[i]))
    expect(cotes(0.6).toSorted()).toEqual(['dessous', 'devant'])
    expect(cotes(0.6 + Math.PI)).toEqual(cotes(0.6).toReversed())
  })
  it("n'existe sur aucun autre circuit", () => {
    for (const f of courses.filter((f) => !f.includes('suzuka'))) expect(socle(lire(f).trace).blocsPont.size, f).toBe(0)
  })
})

it('donne des hauteurs différentes à deux voitures qui se suivent', () => {
  for (let rang = 1; rang < 22; rang++) expect(niveau(rang)).not.toBe(niveau(rang + 1))
})
