import { describe, expect, it, test } from 'vitest'
import { type Course, central, echelonner, lireCourse, place, preparerPilote, refus, rejouer, simuler } from '../src/moteur/index.ts'
import { type Mesure, distributions, fichierCourse, fichiers, nommer, parite } from './lire.ts'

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
      const a = rejouer(p, c.plan, t)
      const ecart = ecartMax(a.T.slice(1), c.attendus[i].passages)
      pire = Math.max(pire, ecart)
      expect(ecart).toBeLessThan(ECART_MAX_S)
      expect(a.reste).toBe(c.attendus[i].reste)
      expect(place(p, a)).toBe(c.attendus[i].place)
    })
  })
  test('chaque situation est couverte', () => {
    const situations = ['safety car', 'VSC', 'drapeau rouge', 'tours de retard', 'trafic', 'pénalité déplacée', 'arrêt ajouté',
      'arrêt supprimé', 'arrêt déplacé']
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
      const a = rejouer(p, p.plan, central(course.par, p.rivaux.length), true)
      expect(ecartMax(a.T.slice(1), Array.from(p.T.slice(1, p.fin + 1))), `${nom} ${code}`).toBeLessThan(ECART_MAX_S)
      expect(a.reste).toBe(p.reste)
      n++
    }
  }
  expect(n).toBeGreaterThan(500)
})

describe('mêmes distributions que Python sur 1 000 tirages', () => {
  // Chaque moteur a ses propres nombres au hasard : on compare des moyennes sur plusieurs graines, à 4 erreurs types près.
  const GRAINES = 20
  it.each(distributions().map((d) => [nommer(d), d] as const))('%s', (_, d) => {
    const p = preparerPilote(ouvrir(d.course), d.pilote)
    const sommes: Record<Mesure, number> = { bas: 0, mediane: 0, haut: 0, place: 0 }
    for (let g = 0; g < GRAINES; g++) {
      const r = simuler(p, d.plan, d.tirages, g)
      sommes.bas += r.gain.bas / GRAINES
      sommes.mediane += r.gain.mediane / GRAINES
      sommes.haut += r.gain.haut / GRAINES
      for (const [rang, part] of r.places) sommes.place += (rang * part) / GRAINES
    }
    for (const m of ['bas', 'mediane', 'haut', 'place'] as const) {
      const tolerance = 4 * d[m].ecart_type * Math.sqrt(1 / GRAINES + 1 / d.graines) + 2e-3
      expect(Math.abs(sommes[m] - d[m].moyenne), m).toBeLessThan(tolerance)
    }
  })
})
