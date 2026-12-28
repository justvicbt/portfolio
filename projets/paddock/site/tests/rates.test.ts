import { expect, test } from 'vitest'
import { apparier } from '../src/moteur/rates.ts'

test.each<[number[], number[], [number, number][]]>([
  [[20], [15], [[20, 15]]],
  [[10, 30], [30, 38], [[10, 30], [30, 38]]],
  [[10, 30], [30], [[30, 30]]],
  [[10, 30], [28], [[30, 28]]],
  [[10, 30], [12], [[10, 12]]],
  [[20], [5, 22], [[20, 22]]],
  [[20], [18, 22], [[20, 18]]],
  [[10, 30], [], []],
])('vrais arrêts %j, choisis %j', (vrais, choisis, paires) => {
  expect([...apparier(vrais, choisis)]).toEqual(paires)
})
