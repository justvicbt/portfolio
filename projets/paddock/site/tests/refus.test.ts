import { expect, test } from 'vitest'
import { type Plan, lireCourse, preparerPilote, refus } from '../src/moteur/index.ts'
import { absente, fichierCourse } from './lire.ts'

test.skipIf(absente('2025-suzuka')).each<[string, Plan, RegExp | null]>([
  ['le vrai plan de Norris', [[1, 'M', 0], [22, 'H', 0]], null],
  ["un arrêt après l'arrivée", [[1, 'M', 0], [54, 'H', 0]], /ne se suivent pas/],
  ['deux arrêts au même tour', [[1, 'M', 0], [20, 'H', 0], [20, 'M', 0]], /ne se suivent pas/],
  ['une gomme sans pente estimée', [[1, 'M', 0], [22, 'I', 0]], /n'est pas estimée/],
  ['un relais que personne n\'a tenté', [[1, 'M', 0], [52, 'H', 0]], /relais trop long/],
  ['une seule gomme', [[1, 'H', 0], [27, 'H', 0]], /deux gommes/],
])('%s', (_, plan, raison) => {
  const suzuka = lireCourse(fichierCourse('2025-suzuka'))
  if (raison) expect(refus(suzuka, plan)).toMatch(raison)
  else expect(refus(suzuka, plan)).toBeNull()
})

test.skipIf(absente('2025-monte-carlo'))('Monaco 2025 impose trois trains', () => {
  const monaco = lireCourse(fichierCourse('2025-monte-carlo'))
  expect(refus(monaco, [[1, 'M', 0], [30, 'H', 0]])).toMatch(/imposait 3 trains/)
})

test.skipIf(absente('2025-melbourne', '2026-mexico-city'))("une course indisponible ou un pilote non modifiable s'expliquent", () => {
  expect(() => lireCourse(fichierCourse('2025-melbourne'))).toThrow(/pluie/)
  expect(() => preparerPilote(lireCourse(fichierCourse('2026-mexico-city')), 'HUL')).toThrow(/purgée sans changement/)
})
