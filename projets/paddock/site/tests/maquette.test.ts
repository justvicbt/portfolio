import { readdirSync, readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { type Cadre, cadrer, drapeau, meilleurCap, niveau, projeter, socle } from '../src/maquette.ts'
import { lireTrace } from '../src/piste.ts'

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
    const plat = lireTrace(trace, 1000, 1000, 0)
    const vue = { cap: 0, haut: Math.PI / 2 }
    const p = projeter({ ...s, Z: s.Z.map(() => 0) }, vue, cadrer({ ...s, Z: s.Z.map(() => 0) }, vue, { x0: 0, y0: 0, x1: 1000, y1: 1000 }))
    const distances = (point: (f: number) => { x: number; y: number }) => Array.from({ length: 20 }, (_, i) => {
      const [a, b] = [point(i / 20), point(((i + 7) % 20) / 20)]
      return Math.hypot(a.x - b.x, a.y - b.y)
    })
    const [a, b] = [distances((f) => ({ x: plat.point(f)[0], y: plat.point(f)[1] })), distances(p.point)]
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

it('donne des hauteurs différentes à deux voitures qui se suivent', () => {
  for (let rang = 1; rang < 22; rang++) expect(niveau(rang)).not.toBe(niveau(rang + 1))
})
