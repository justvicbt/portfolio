import { describe, expect, it, test } from 'vitest'
import {
  type Course, central, echelonner, lireCourse, place, preparerPilote, refus, rejouer, simuler, suivreRates, toursCourus,
} from '../src/moteur/index.ts'
import { type Mesure, distributions, fichierCourse, fichiers, nommer, parite, toutes } from './lire.ts'

const ECART_MAX_S = 1e-3
const cas = parite()
const courses = new Map<string, Course>()
function ouvrir(nom: string): Course {
  const c = courses.get(nom) ?? lireCourse(fichierCourse(nom))
  courses.set(nom, c)
  return c
}
const ecartMax = (a: ArrayLike<number>, b: number[]) => b.reduce((m, x, i) => Math.max(m, Number.isNaN(a[i]) ? Infinity : Math.abs(a[i] - x)), 0)

describe('mêmes heures que Python', () => {
  let pire = 0
  it.each(cas.map((c) => [nommer(c), c] as const))('%s', (_, c) => {
    const course = ouvrir(c.course)
    const p = preparerPilote(course, c.pilote)
    expect(refus(course, c.plan)).toBeNull()
    const tirages = [central(course.par, p.rivaux.length), ...c.tirages.map(echelonner(course.par))]
    tirages.forEach((t, i) => {
      const a = rejouer(p, c.plan, t, { rates: suivreRates(p, c.plan, c.normal) })
      const ecart = ecartMax(a.T.slice(1), c.attendus[i].passages)
      pire = Math.max(pire, ecart)
      expect(ecart).toBeLessThan(ECART_MAX_S)
      expect(a.reste).toBe(c.attendus[i].reste)
      expect(toursCourus(p, a.T)).toBe(c.attendus[i].tours)
      expect(place(p, a)).toBe(c.attendus[i].place)
    })
  })
  test.skipIf(!toutes || !!process.env.PARITE)('chaque situation est couverte', () => {
    const situations = ['safety car', 'VSC', 'drapeau rouge', 'tours de retard', 'trafic', 'pénalité déplacée', 'arrêt raté',
      'arrêt raté neutralisé', 'arrêt normal', 'tour perdu ou gagné', 'arrêt ajouté', 'arrêt supprimé', 'arrêt déplacé']
    for (const s of situations) expect(cas.filter((c) => c.situations.includes(s)).length).toBeGreaterThanOrEqual(5)
    expect(cas.length).toBeGreaterThanOrEqual(50)
    console.log(`${cas.length} scénarios, ${cas.length * 6} calculs, écart maximal ${pire.toExponential(1)} s`)
  })
})

test('le vrai plan, recalculé en entier, redonne la course de chaque pilote modifiable', () => {
  let n = 0
  for (const nom of fichiers.map((f) => f.replace('.json', ''))) {
    const f = fichierCourse(nom)
    if (!f.modele) continue
    const course = ouvrir(nom)
    for (const { code } of f.pilotes.filter((p) => p.modifiable)) {
      const p = preparerPilote(course, code)
      const a = rejouer(p, p.plan, central(course.par, p.rivaux.length), { forcer: true })
      expect(ecartMax(a.T.slice(1), Array.from(p.T.slice(1, p.fin + 1))), `${nom} ${code}`).toBeLessThan(ECART_MAX_S)
      expect(a.reste).toBe(p.reste)
      expect(toursCourus(p, a.T)).toBe(p.fin)
      const { place: officielle, ecart_classement } = course.pilotes[p.j]
      expect(ecart_classement?.calculee ?? officielle, `${nom} ${code} : écart de place non signalé`).toBe(place(p, a))
      n++
    }
  }
  expect(n).toBeGreaterThan(toutes ? 500 : 0)
})

describe('mêmes distributions que Python sur 1 000 tirages', () => {
  // Chaque moteur a ses propres nombres au hasard : on compare des moyennes sur plusieurs graines, à 4 erreurs types près.
  const GRAINES = 20
  it.each(distributions().map((d) => [nommer(d), d] as const))('%s', (_, d) => {
    const p = preparerPilote(ouvrir(d.course), d.pilote)
    const sommes: Record<Mesure, number> = { bas: 0, mediane: 0, haut: 0, place: 0, change: 0 }
    for (let g = 0; g < GRAINES; g++) {
      const r = simuler(p, d.plan, { tirages: d.tirages, graine: g, normal: d.normal })
      sommes.change += (r.retard.perdu + r.retard.gagne) / GRAINES
      sommes.bas += (r.gain?.bas ?? NaN) / GRAINES
      sommes.mediane += (r.gain?.mediane ?? NaN) / GRAINES
      sommes.haut += (r.gain?.haut ?? NaN) / GRAINES
      for (const [rang, part] of r.places) sommes.place += (rang * part) / GRAINES
    }
    for (const m of ['bas', 'mediane', 'haut', 'place', 'change'] as const) {
      if (d.change.moyenne > 0.5 && 'bas mediane haut'.includes(m)) {      // un tour changé dans la majorité : pas de secondes
        expect(sommes[m]).toBeNaN()
        continue
      }
      const tolerance = 4 * d[m].ecart_type * Math.sqrt(1 / GRAINES + 1 / d.graines) + 2e-3
      expect(Math.abs(sommes[m] - d[m].moyenne), m).toBeLessThan(tolerance)
    }
  })
})
