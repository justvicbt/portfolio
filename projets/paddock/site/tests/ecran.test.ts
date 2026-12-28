import { describe, expect, it, test } from 'vitest'
import { type Adresse, ecrireAdresse, lireAdresse, lirePlan } from '../src/adresse.ts'
import { type Plan, type Resultat, arrets, lireCourse, preparerPilote, refus, simuler } from '../src/moteur/index.ts'
import { heures, lireTrace, passages, situer, voiture } from '../src/piste.ts'
import { ajouter, bornes, changerGomme, deplacer, dessinable } from '../src/plan.ts'
import { arrondirEnsemble, de, famille, finitAvec, phrase, pourcent, sansCodes, signe } from '../src/textes.ts'
import { fichierCourse, fichiers } from './lire.ts'

const lire = (chemin: string) => lireAdresse(new URL(chemin, 'http://x'))

describe('adresse', () => {
  it('ouvre Suzuka 2025 avec Norris par défaut', () => {
    expect(lire('/')).toEqual({ course: '2025-suzuka', pilote: 'NOR', plan: null, normal: false })
  })
  it('garde tout le scénario, aller et retour', () => {
    const a: Adresse = { course: '2026-austin', pilote: 'ALO', plan: [[1, 'S', 0], [29, 'M', 0], [42, 'S', 3]], normal: true }
    expect(ecrireAdresse(a)).toBe('/2026/austin?pilote=ALO&plan=S1-M29-S42a3&arret=normal')
    expect(lire(ecrireAdresse(a))).toEqual(a)
  })
  it.each(['', 'M1-', 'M1-X20', 'M1-H200', 'M-H20', '<script>'])('ignore un plan illisible : %s', (t) => expect(lirePlan(t)).toBeNull())
  it('un plan lisible mais absurde ne se dessine pas', () => {
    for (const t of ['M2-H20', 'M1-H20-M20', 'M1-H60', 'M1-H0']) expect(dessinable(lirePlan(t)!, 53), t).toBe(false)
    expect(dessinable(lirePlan('M1-H53')!, 53)).toBe(true)
  })
})

describe('plan', () => {
  const plan: Plan = [[1, 'S', 0], [29, 'M', 0], [43, 'S', 3]]
  it('un arrêt reste entre ses voisins et garde son train', () => {
    expect(bornes(plan, 1, 55)).toEqual([1, 41])
    expect(bornes(plan, 2, 55)).toEqual([29, 54])
    expect(arrets(deplacer(plan, 1, 99, 55))).toEqual([41, 42])
    expect(arrets(deplacer(plan, 1, -5, 55))).toEqual([1, 42])
    expect(deplacer(plan, 2, 40, 55)[2]).toEqual([41, 'S', 3])
  })
  it("un train garde l'âge du vrai train de même gomme, sinon il est neuf", () => {
    expect(changerGomme(plan, 2, 'H', plan)[2]).toEqual([43, 'H', 0])
    expect(changerGomme(changerGomme(plan, 2, 'H', plan), 2, 'S', plan)).toEqual(plan)
  })
  it('un arrêt ajouté donne un plan permis pour tous les pilotes modifiables qui peuvent en avoir un', () => {
    let refuses = 0
    let n = 0
    for (const nom of fichiers.map((f) => f.replace('.json', ''))) {
      const f = fichierCourse(nom)
      if (!f.modele) continue
      const c = lireCourse(f)
      for (const { code } of f.pilotes.filter((p) => p.modifiable)) {
        const p = preparerPilote(c, code)
        const ajoute = ajouter(c, p, p.plan)
        expect(dessinable(ajoute, p.fin)).toBe(true)
        expect(ajoute.length).toBe(p.plan.length + 1)
        refuses += Number(refus(c, ajoute) !== null)
        n++
      }
    }
    expect(refuses / n).toBeLessThan(0.02)
  })
})

describe('textes', () => {
  const resultat = (places: [number, number][], retard = {}, gain: unknown = {}) =>
    ({ places: new Map(places), retard: { reel: 0, simule: 0, part: 1, perdu: 0, gagne: 0, ...retard }, gain }) as unknown as Resultat
  it('répond en une phrase', () => {
    const s = "Si les autres n'avaient rien changé, Norris aurait fini"
    expect(phrase('Norris', resultat([[1, 0.32], [2, 0.33], [3, 0.35]]), 2)).toBe(`${s} 1er dans 32\u00a0% des simulations.`)
    expect(phrase('Norris', resultat([[6, 0.1], [7, 0.31], [8, 0.59]]), 8)).toBe(`${s} 7e ou mieux dans 41\u00a0% des simulations.`)
    expect(phrase('Norris', resultat([[7, 0.05], [8, 0.2], [9, 0.75]]), 8)).toBe(`${s} 9e dans 75\u00a0% des simulations.`)
    expect(phrase('Norris', resultat([[1, 0.6], [2, 0.4]]), 1)).toBe(`${s} 1er dans 60\u00a0% des simulations.`)
    expect(phrase('Norris', resultat([[15, 1]], { simule: 1, part: 0.77 }, null), 8)).toBe(`${s} avec un tour de retard dans 77\u00a0% des simulations.`)
  })
  it('dit le retard gagné ou perdu', () => {
    expect(finitAvec(2, 1)).toBe("avec deux tours de retard au lieu d'un tour")
    expect(finitAvec(0, 1)).toBe("dans le même tour que le premier au lieu d'un tour de retard")
  })
  it('écrit les nombres et les noms', () => {
    expect([signe(4.23), signe(-0.12), signe(-0.04)]).toEqual(['+4,2', '−0,1', '0,0'])
    expect([pourcent(0.003), pourcent(0.998), pourcent(1)]).toEqual(['moins de 1\u00a0%', 'plus de 99\u00a0%', '100\u00a0%'])
    expect([famille('Lando NORRIS', 'NOR'), famille('Nico HULKENBERG', 'HUL'), famille(null, 'XXX')]).toEqual(['Norris', 'Hülkenberg', 'XXX'])
    expect([de('Norris'), de('Albon')]).toEqual(['de Norris', "d'Albon"])
    expect(sansCodes('décalé par PIA, COL', [{ code: 'PIA', nom: 'Oscar PIASTRI' }])).toBe('décalé par Piastri, COL')
  })
  it('les parts affichées s\'additionnent', () => {
    for (const v of [[-1.26, -0.14, 1.54], [0.05, 0.05, 0.05], [-0.04, 0.04, -0.04], [29.44, -0.94, 2.46, 0.14]]) {
      const somme = arrondirEnsemble(v).reduce((s, x) => s + x, 0)
      expect(somme).toBeCloseTo(Math.round(v.reduce((s, x) => s + x, 0) * 10) / 10, 9)
    }
  })
  it('un tour gagné ou perdu dans une majorité retire les secondes', () => {
    const p = preparerPilote(lireCourse(fichierCourse('2025-montreal')), 'HUL')
    const r = simuler(p, [[1, 'M', 0], [30, 'H', 1]])
    expect(r.gain).toBeNull()
    expect(r.retard).toMatchObject({ reel: 0, simule: 1 })
    expect(r.milieu.length).toBe(p.fin)
  })
})

describe('circuit', () => {
  const f = fichierCourse('2025-suzuka')
  const nor = f.pilotes.find((p) => p.code === 'NOR')!
  it('place une voiture entre deux passages, et la dit aux stands pendant un arrêt', () => {
    const v = voiture(heures(nor), passages(nor), nor.etat_piste)
    expect([...v.entrees]).toEqual([21])
    expect(situer(v, (v.T[9] + v.T[10]) / 2)).toEqual({ fraction: 0.5, auxStands: false })
    expect(situer(v, v.T[21] + 1)?.auxStands).toBe(true)
    expect(situer(v, v.T[22])).toEqual({ fraction: 1, auxStands: false })
    expect(situer(v, v.T[53] + 1)).toBeNull()
  })
  test('chaque tracé tient dans son cadre et avance sans retour', () => {
    for (const nom of fichiers) {
      const { point } = lireTrace(fichierCourse(nom.replace('.json', '')).trace, 440, 270, 26)
      for (let i = 0; i <= 200; i++) {
        const [x, y] = point(i / 200)
        expect(x > 25 && x < 415 && y > 25 && y < 245, `${nom} ${i}`).toBe(true)
      }
    }
  })
})
