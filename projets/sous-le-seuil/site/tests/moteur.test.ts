import { describe, expect, it, test } from 'vitest'
import {
  DESACTIVE, SCENARIOS, changer, conseil, dossiers, estVu, parCran, parJour, quiPassent, seul, unCranPlusBas, utiles, vus,
} from '../src/moteur/index.ts'
import { avec, donnees as d, parite, reglages } from './lire.ts'

describe('mêmes effectifs que Python, sur les 28 561 réglages', () => {
  it.each([['dossiers', dossiers], ['utiles', utiles], ['reseaux', vus]] as const)('%s', (nom, calculer) => {
    expect(reglages.length).toBe(28_561)
    expect(parite[nom].length).toBe(reglages.length)
    expect(reglages.filter((r, i) => calculer(d, r) !== parite[nom][i])).toEqual([])
  })
})

test.each([
  [avec(null, 16, 8, 5_000), 5_546, 924, 511, 108],
  [avec(null, 16, 8, 2_000), 8_488, 1_415, 572, 114],
  [avec(null, 16, null, null), 217, 36, 8, 7],
  [avec(null, null, 8, null), 2_471, 412, 213, 50],
  [avec(null, null, null, 5_000), 2_897, 483, 317, 91],
  [avec(50_000, null, null, null), 23_164, 3_861, 76, 29],
  [avec(10_000, 3, 3, 100), 120_001, 20_000, 2_493, 193],
])('valeurs attendues par la consigne : %j', (r, n, jour, bons, reseaux) => {
  expect([dossiers(d, r), parJour(d, dossiers(d, r)), utiles(d, r), vus(d, r)]).toEqual([n, jour, bons, reseaux])
})

test('le réglage retenu est celui de Python', () => expect(d.retenu).toEqual(avec(null, 16, 8, 5_000)))

test('un cran de moins', () => {
  expect(unCranPlusBas(d, d.retenu, 3)).toEqual({ reseaux: 6, dossiers: 491 })
  expect(unCranPlusBas(d, avec(10_000, null, null, null), 0)).toBeNull()
})

describe('le conseil le moins cher', () => {
  const passent = d.reseaux.filter((x) => !estVu(x, d.retenu))
  it("attrape le réseau, et aucun autre changement d'un seul scénario ne coûte moins", () => {
    expect(passent.length).toBe(87)
    let sans = 0
    for (const x of passent) {
      // Tous les crans de tous les scénarios, sans rien supposer.
      const prix = SCENARIOS.flatMap((s) => Array.from({ length: 13 }, (_, cran) => changer(d.retenu, s, cran)))
        .filter((r) => estVu(x, r)).map((r) => dossiers(d, r) - dossiers(d, d.retenu))
      const c = conseil(d, d.retenu, x)
      if (!c) {
        sans++
        expect(prix).toEqual([])
        continue
      }
      expect(estVu(x, changer(d.retenu, c.scenario, c.cran))).toBe(true)
      expect(c.cout).toBe(Math.min(...prix))
    }
    expect(sans).toBe(2)
  })
  it('ne dit rien pour un réseau déjà vu', () => {
    expect(conseil(d, d.retenu, d.reseaux.find((x) => estVu(x, d.retenu))!)).toBeNull()
  })
  it('range les réseaux du moins cher au plus cher, puis ceux sans solution', () => {
    const ordre = quiPassent(d, d.retenu)
    const prix = ordre.map((x) => conseil(d, d.retenu, x)?.cout ?? Infinity)
    expect(prix).toEqual([...prix].sort((a, b) => (a === b ? 0 : a - b)))
    expect(ordre.length).toBe(87)
    const [premier] = ordre
    expect([premier.comptes, premier.paiements, premier.montant]).toEqual([13, 12, 150_000])
    expect(conseil(d, d.retenu, premier)).toMatchObject({ scenario: 1, cran: d.crans[1].indexOf(12), dossiers: 116 })
  })
})

test('les lignes au-dessus du seuil font les dossiers du scénario seul', () => {
  for (const s of SCENARIOS) {
    const lignes = parCran(d, s)
    for (let cran = 0; cran <= DESACTIVE; cran++) {
      const somme = (l: number[]) => l.slice(cran + 1).reduce((a, b) => a + b, 0)
      expect([somme(lignes.dossiers), somme(lignes.utiles)]).toEqual([dossiers(d, seul(s, cran)), utiles(d, seul(s, cran))])
    }
  }
})

test('ce que la fiche dit en plus : valeurs attendues par la consigne', () => {
  const compter = (cle: 'suite' | 'grosAvant') => {
    const lot = d.reseaux.filter((x) => x[cle])
    return [lot.length, lot.filter((x) => !estVu(x, d.retenu)).length]
  }
  expect(compter('suite')).toEqual([84, 48])
  expect(compter('grosAvant')).toEqual([8, 5])
})
test("à prix égal, d'abord les réseaux finis, puis les plus petits", () => {
  const ordre = quiPassent(d, d.retenu)
  const prix = ordre.map((x) => conseil(d, d.retenu, x)?.cout)
  let egaux = 0
  for (let i = 1; i < ordre.length; i++) {
    if (prix[i] !== prix[i - 1]) continue
    egaux++
    const [avant, apres] = [ordre[i - 1], ordre[i]]
    expect(Number(avant.suite) <= Number(apres.suite)).toBe(true)
    if (avant.suite === apres.suite) expect(avant.comptes).toBeLessThanOrEqual(apres.comptes)
  }
  expect(egaux).toBeGreaterThan(50)
  // Le troisième montre 250 M$, et la fiche dit pourquoi Montant élevé ne le voit pas.
  expect([ordre[2].montant, ordre[2].grosAvant, ordre[2].comptes]).toEqual([250_000_000, true, 9])
})

test('33 réseaux sont dessinés en plusieurs morceaux', () => {
  expect(d.reseaux.length).toBe(195)
  expect(d.reseaux.filter((x) => x.morceaux > 1).length).toBe(33)
})
