import { describe, expect, it, test } from 'vitest'
import { COMPTES_FLECHES, flecher, tracer } from '../src/dessin.ts'
import { SCENARIOS } from '../src/moteur/index.ts'
import { coter, cranLePlusProche, dessous, disposer } from '../src/scene.ts'
import { donnees as d } from './lire.ts'

const LARGEURS = [320, 360, 390, 819, 820, 1099, 1100, 1199, 1440, 1721, 2560]

describe.each(LARGEURS)('à %i pixels de large', (largeur) => {
  const c = coter(largeur)
  it('tout tient dans la scène', () => {
    expect(c.gauche + c.axe + c.droite).toBe(c.largeur)
    expect(c.xPoignee).toBeGreaterThanOrEqual(0)
    expect(c.xPoignee + c.poignee).toBeLessThanOrEqual(c.largeur)
    expect(c.marge + c.xCarres + c.lCarres).toBe(largeur)
  })
  it.each(SCENARIOS)('chaque réseau a sa place, dans la ligne de son cran, scénario %i', (s) => {
    const { rangs, places, bornes, hauteur } = disposer(d, s, c)
    expect(new Set(places.map((p) => `${p.x} ${p.y}`)).size).toBe(195)
    const parCrans = new Map(rangs.map((r) => [r.crans, r]))
    for (const [i, p] of places.entries()) {
      const r = parCrans.get(d.reseaux[i].crans[s])!
      expect(p.x).toBeGreaterThanOrEqual(0)
      expect(p.y).toBeGreaterThanOrEqual(r.y - 1)
      expect(p.y + c.cote).toBeLessThanOrEqual(r.y + r.hauteur + 1)
    }
    // Les lignes se suivent, et la ligne du curseur passe juste au-dessus du premier rang sous le seuil.
    for (const [i, r] of rangs.entries()) if (i) expect(r.y).toBeCloseTo(rangs[i - 1].y + rangs[i - 1].hauteur, 6)
    for (let cran = 0; cran <= 12; cran++) expect(bornes[cran]).toBeCloseTo(rangs.find((r) => dessous(r.crans, cran))!.y, 6)
    expect(hauteur).toBeGreaterThan(rangs.at(-1)!.y + rangs.at(-1)!.hauteur)
  })
})

test('tirer amène au cran le plus proche, dans les deux sens', () => {
  const { bornes } = disposer(d, 3, coter(1440))
  for (let cran = 0; cran <= 12; cran++) expect(cranLePlusProche(bornes, bornes[cran] + 3)).toBe(cran)
  expect(cranLePlusProche(bornes, -500)).toBe(12)
  expect(cranLePlusProche(bornes, 5_000)).toBe(0)
})

describe('dessins', () => {
  it('un trait par couple de comptes, un point par compte', () => {
    for (const r of d.reseaux) {
      const { traits, points } = tracer(r)
      expect(points.match(/h0/g)!.length).toBe(r.comptes)
      expect(traits.match(/L/g)!.length).toBeLessThanOrEqual(r.liens.length / 2)
    }
  })
  it('les flèches vont du payeur vers le payé', () => {
    const deux = { ...d.reseaux[0], comptes: 2, points: [10, 50, 90, 50], liens: [0, 1] }
    expect(flecher(deux, 5)).toBe('M60.5 50.0L55.5 52.4L55.5 47.6z')
    expect(flecher({ ...deux, liens: [1, 0] }, 5)).toMatch(/^M39\.5 50\.0L44\.5/)
    expect(flecher({ ...deux, liens: [0, 0] }, 5)).toBe('')
  })
  it('restent lisibles : aucune au-delà de 25 comptes, au moins une en dessous', () => {
    for (const r of d.reseaux) {
      const n = flecher(r, 5).match(/z/g)?.length ?? 0
      if (r.comptes > COMPTES_FLECHES) expect(n).toBe(0)
      else expect(n, `réseau ${r.rang}`).toBeGreaterThan(0)
    }
  })
})
