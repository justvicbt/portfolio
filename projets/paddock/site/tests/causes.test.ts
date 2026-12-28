import { expect, test } from 'vitest'
import {
  type Causes, type Plan, central, echelonner, gain, lireCourse, preparerPilote, rejouer, sansCause, simuler, suivreRates, tirer,
} from '../src/moteur/index.ts'
import { absente, fichierCourse, parite } from './lire.ts'

const somme = (c: Causes) => Object.values(c).reduce((s, x) => s + x, 0)
const ouvrir = (nom: string, code: string) => preparerPilote(lireCourse(fichierCourse(nom)), code)

test('la somme des causes est le gain, à chaque simulation de chaque scénario de référence', () => {
  for (const c of parite()) {
    const p = ouvrir(c.course, c.pilote)
    const echelle = echelonner(p.course.par)
    for (const t of [central(p.course.par, p.rivaux.length), ...c.tirages.map(echelle)]) {
      const causes = sansCause()
      const a = rejouer(p, c.plan, t, { rates: suivreRates(p, c.plan, c.normal), causes })
      expect(somme(causes)).toBeCloseTo(gain(p, a), 6)
    }
  }
})

test.skipIf(absente('2025-suzuka'))('la moyenne affichée est la somme des causes affichées', () => {
  const r = simuler(ouvrir('2025-suzuka', 'NOR'), [[1, 'M', 0], [18, 'H', 0]])
  expect(somme(r.gain!.causes)).toBeCloseTo(r.gain!.moyenne, 6)
})

test.skipIf(absente('2025-suzuka'))('la part des pneus est celle du modèle, tour par tour', () => {
  const p = ouvrir('2025-suzuka', 'NOR')
  const { moyenne: m } = p.course.par.modele         // [niveau M, niveau H, pente M, pente H, tendance]
  const causes = sansCause()
  rejouer(p, [[1, 'M', 0], [18, 'H', 0]], central(p.course.par, p.rivaux.length), { causes })
  let attendu = 0
  for (let n = 18; n <= 21; n++) attendu += m[0] + m[2] * (n - 1) - (m[1] + m[3] * (n - 18))      // du dur neuf au lieu du médium usé
  for (let n = 22; n <= p.fin; n++) attendu += m[3] * (n - 22) - m[3] * (n - 18)                  // puis du dur plus vieux de 4 tours
  expect(causes.pneus).toBeCloseTo(attendu, 6)
  expect(causes.neutralisations).toBe(0)
  expect(causes.rates).toBe(0)
})

test.skipIf(absente('2026-austin'))('un arrêt raté retiré rend ses secondes, et rien d\'autre ne les explique', () => {
  const p = ouvrir('2026-austin', 'ALO')
  const [[tour, enTrop]] = p.rates
  expect(tour).toBe(42)
  const t = tirer(p.course, p.rivaux.length, 1, 1)[0]
  const refaire = (plan: Plan, normal: boolean) => {
    const causes = sansCause()
    rejouer(p, plan, t, { rates: suivreRates(p, plan, normal), causes })
    return causes
  }
  expect(refaire(p.plan, true).rates).toBeCloseTo(enTrop, 6)
  const avance: Plan = p.plan.map(([d, g, a], i) => [d - Number(i === 2), g, a])
  expect(refaire(avance, true).rates).toBeCloseTo(enTrop, 6)
  expect(refaire(avance, false).rates).toBeCloseTo(0, 6)
})
