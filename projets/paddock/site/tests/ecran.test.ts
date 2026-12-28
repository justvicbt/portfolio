import { describe, expect, it, test } from 'vitest'
import { type Adresse, accueil, ecrireAdresse, lireAdresse, lirePlan } from '../src/adresse.ts'
import { type Plan, type Resultat, arrets, lireCourse, place, preparerPilote, refus, simuler } from '../src/moteur/index.ts'
import { type Nom, comparables, heures, lireTrace, passages, placerNoms, situer, suivreEcart, voiture } from '../src/piste.ts'
import { ajouter, bornes, changerGomme, deplacer, dessinable } from '../src/plan.ts'
import { arrondirEnsemble, de, encreSur, famille, finitAvec, issues, phrase, phraseEcart, phraseRetard, pourcent, sansCodes, signe } from '../src/textes.ts'
import { absente, fichierCourse, fichiers, nommer, parite } from './lire.ts'

const lire = (chemin: string) => lireAdresse(new URL(chemin, 'http://x'))

describe('adresse', () => {
  it('ouvre Suzuka 2025 avec Norris par défaut, ou la première course publiée', () => {
    expect(accueil({ courses: 'toutes' })).toEqual({ course: '2025-suzuka', pilote: 'NOR' })
    expect(accueil({ courses: ['2025-monza', '2025-suzuka'] })).toEqual({ course: '2025-suzuka', pilote: 'NOR' })
    expect(accueil({ courses: ['2025-monza', '2026-austin'] })).toEqual({ course: '2025-monza', pilote: null })
    expect(accueil({ courses: 'toutes', sauf: ['2025-suzuka'] })).toEqual({ course: '2026-suzuka', pilote: null })
    expect(fichiers).toContain(`${lire('/').course}.json`)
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
    const dire = (places: [number, number][], reelle: number) => phrase('Norris', resultat(places), reelle)
      .replace("Si les autres n'avaient rien changé, Norris aurait ", '').replaceAll('\u00a0', ' ')
    expect(dire([[1, 0.32], [2, 0.33], [3, 0.35]], 2)).toBe('fait mieux que 2e dans 32 % des simulations, et moins bien dans 35 %.')
    expect(dire([[16, 0.04], [17, 0.96]], 17)).toBe('gardé sa 17e place dans 96 % des simulations, et fait mieux dans 4 %.')
    expect(dire([[2, 0.95], [3, 0.05]], 2)).toBe('gardé sa 2e place dans 95 % des simulations, et fait moins bien dans 5 %.')
    expect(dire([[1, 0.03], [2, 0.95], [3, 0.02]], 2)).toBe('gardé sa 2e place dans 95 % des simulations, fait mieux dans 3 % et moins bien dans 2 %.')
    expect(dire([[2, 0.995], [3, 0.005]], 2)).toBe('gardé sa 2e place dans 100 % des simulations.')
    expect(dire([[7, 0.4], [8, 0.595], [9, 0.005]], 8)).toBe('fait mieux que 8e dans 40 % des simulations, et gardé sa place dans 60 %.')
    expect(dire([[7, 0.005], [8, 0.2], [9, 0.795]], 8)).toBe('fait moins bien que 8e dans 80 % des simulations, et gardé sa place dans 20 %.')
    expect(dire([[15, 1]], 16)).toBe('fait mieux que 16e dans 100 % des simulations.')
    expect(dire([[1, 0.005], [6, 0.995]], 1)).toBe('perdu la 1re place dans 100 % des simulations.')
    expect(dire([[1, 0.4], [2, 0.6]], 1)).toBe("perdu la 1re place dans 60 % des simulations, et l'aurait gardée dans 40 %.")
    expect(dire([[1, 0.95], [2, 0.05]], 1)).toBe("gardé la 1re place dans 95 % des simulations, et l'aurait perdue dans 5 %.")
  })
  it('met le tour perdu sur une deuxième ligne, sans changer la phrase', () => {
    const r = resultat([[8, 0.26], [15, 0.74]], { simule: 1, part: 0.77 }, null)
    expect(phrase('Norris', r, 8)).toMatch(/aurait fait moins bien que 8e dans 74\u00a0% des simulations, et gardé sa place dans 26\u00a0%\.$/)
    expect(phraseRetard(r)).toBe('Il finit avec un tour de retard dans 77\u00a0% des simulations.')
    expect(phraseRetard(resultat([[8, 1]]))).toBeNull()
  })
  it('cite toujours un côté qui atteint 1 %, favorable ou non', () => {
    const verifier = (r: Resultat, reelle: number, ou: string) => {
      const s = phrase('X', r, reelle)
      const { mieux, pareil, moins } = issues(r, reelle)
      const cite = [[mieux, /fait mieux/], [moins, reelle === 1 ? /perdue?/ : /moins bien/]] as const
      for (const [part, mots] of cite) expect(mots.test(s), `${ou} : ${s}`).toBe(part >= 0.01)
      if ((mieux < 0.01 || moins < 0.01) && pareil >= 0.01) expect(s, ou).toMatch(/gardée?/)
    }
    for (let k = 0; k <= 200; k++) {                 // tous les partages, au demi-point près
      for (let m = 0; m <= 200 - k; m++) {
        verifier(resultat([[4, k / 200], [5, (200 - k - m) / 200], [6, m / 200]]), 5, `${k} ${m}`)
        if (k === 0) verifier(resultat([[1, (200 - m) / 200], [6, m / 200]]), 1, `vainqueur ${m}`)
      }
    }
    for (const c of parite()) {
      const p = preparerPilote(lireCourse(fichierCourse(c.course)), c.pilote)
      verifier(simuler(p, c.plan, { normal: c.normal, tirages: 200 }), place(p, p), nommer(c))
    }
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
  test.skipIf(absente('2025-montreal'))('un tour gagné ou perdu dans une majorité retire les secondes', () => {
    const p = preparerPilote(lireCourse(fichierCourse('2025-montreal')), 'HUL')
    const r = simuler(p, [[1, 'M', 0], [30, 'H', 1]])
    expect(r.gain).toBeNull()
    expect(r.retard).toMatchObject({ reel: 0, simule: 1 })
    expect(r.milieu.length).toBe(p.fin)
  })
})

describe('circuit', () => {
  test.skipIf(absente('2025-suzuka'))('place une voiture entre deux passages, et la dit aux stands pendant un arrêt', () => {
    const nor = fichierCourse('2025-suzuka').pilotes.find((p) => p.code === 'NOR')!
    const v = voiture(heures(nor), passages(nor), nor.etat_piste)
    expect([...v.entrees]).toEqual([21])
    expect(situer(v, (v.T[9] + v.T[10]) / 2)).toEqual({ fraction: 0.5, auxStands: false })
    expect(situer(v, v.T[21] + 1)?.auxStands).toBe(true)
    expect(situer(v, v.T[22])).toEqual({ fraction: 1, auxStands: false })
    expect(situer(v, v.T[53] + 1)).toBeNull()
  })
  it("ne compare l'écart qu'à nombre d'arrêts égal, ou une fois tous les arrêts faits", () => {
    const tours = (a: number[], b: number[]) => comparables(a, b, 10).flatMap((ok, n) => (ok ? [n] : []))
    expect(tours([4], [4])).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    expect(tours([3], [6])).toEqual([0, 1, 2, 7, 8, 9, 10])
    expect(tours([2, 6], [4])).toEqual([0, 1, 5, 7, 8, 9, 10])                 // un arrêt de moins, mais plus rien à venir
    expect(tours([], [5])).toEqual([0, 1, 2, 3, 4, 6, 7, 8, 9, 10])
  })
  describe("l'écart avec le vrai pilote", () => {
    const T = (tours: number[]) => Float64Array.from(tours)
    const reel = { T: T([0, 90, 180, 270, 380, 470, 560]), arrets: [3] }          // s'arrête au tour 3, 20 s perdues au tour 4
    const vous = { T: T([0, 90, 200, 288, 376, 464, 552]), arrets: [1] }
    const dire = (u: number, etat = 'GGGGGG', v = vous) => phraseEcart('Norris', suivreEcart(reel, v, etat)(u)).replaceAll('\u00a0', ' ')
    it("se lit en secondes à nombre d'arrêts égal, et glisse d'un passage à l'autre", () => {
      expect(dire(0)).toBe('Vous êtes à hauteur du vrai Norris.')
      expect(dire(4)).toBe("Vous avez 4,0 s d'avance sur le vrai Norris.")
      expect(dire(4.5)).toBe("Vous avez 5,0 s d'avance sur le vrai Norris.")
      expect(dire(5, 'GGGGGG', { ...vous, T: T([0, 90, 200, 288, 390, 482.5, 570]) })).toBe('Vous avez 12,5 s de retard sur le vrai Norris.')
    })
    it("dit l'arrêt de moins ou de plus quand l'écart en contient un", () => {
      expect([dire(1), dire(2.5)]).toEqual(Array(2).fill('Le vrai Norris a fait un arrêt de moins.'))
      expect(dire(3.5)).toBe('')                                                 // le vrai pilote est aux stands
      expect(phraseEcart('Norris', suivreEcart(vous, reel, 'GGGGGG')(2))).toBe('Le vrai Norris a fait un arrêt de plus.')
      expect(phraseEcart('Norris', { arrets: -2 })).toBe('Le vrai Norris a fait deux arrêts de moins.')
    })
    it('se tait sous drapeau rouge, à un tour près et quand les heures manquent', () => {
      expect(dire(4.5, 'GGGGRG')).toBe('')
      expect(dire(5, 'GGGGGG', { ...vous, T: vous.T.map((t) => t + 100) })).toBe('')
      expect(dire(5, 'GGGGGG', { ...vous, T: vous.T.slice(0, 5) })).toBe('')
    })
  })
  test('le code de chaque voiture se lit sur la couleur de son écurie', () => {
    for (const f of fichiers) for (const p of fichierCourse(f.replace('.json', '')).pilotes) expect(encreSur(p.couleur!).contraste, `${f} ${p.code}`).toBeGreaterThan(4.5)
    expect([encreSur('FF8000').encre, encreSur('E80020').encre]).toEqual(['#000', '#fff'])
  })
  const cadre = { largeur: 440, hauteur: 270, ligne: 16 }
  const seTouchent = (noms: Nom[]) => {
    const poses = noms.flatMap((n) => {
      const c = placerNoms(noms, cadre).get(n.cle)
      return c ? [{ ...c, l: n.largeur }] : []
    })
    return poses.some((a, i) => poses.some((b, j) => j > i && Math.abs(a.x - b.x) < (a.l + b.l) / 2 - 1e-9 && Math.abs(a.y - b.y) < cadre.ligne - 1e-9))
  }
  it('deux noms ne se superposent jamais, à chaque tour de toutes les courses', () => {
    for (const nom of fichiers) {
      const course = fichierCourse(nom.replace('.json', ''))
      const trace = lireTrace(course.trace, cadre.largeur, cadre.hauteur, 26)
      const voitures = course.pilotes.map((p) => [p.code, voiture(heures(p), passages(p), p.etat_piste)] as const)
      const reference = voitures[0][1].T
      for (let n = 1; n < reference.length; n++) {
        const noms = voitures.flatMap(([cle, v]): Nom[] => {
          const s = situer(v, reference[n] - 20)
          if (!s) return []
          const [x, y] = trace.point(s.fraction)
          return [{ cle, x, y, rayon: 7, largeur: 32 }]
        })
        expect(seTouchent(noms), `${nom} tour ${n}`).toBe(false)
      }
    }
  })
  it('un nom sans place se cache, les premiers passent avant', () => {
    const noms = Array.from({ length: 40 }, (_, i): Nom => ({ cle: String(i), x: 220, y: 135, rayon: 5, largeur: 32 }))
    const poses = placerNoms(noms, cadre)
    expect(poses.get('0')).not.toBeNull()
    expect([...poses.values()].filter((p) => p === null).length).toBeGreaterThan(20)
    expect(seTouchent(noms)).toBe(false)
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
