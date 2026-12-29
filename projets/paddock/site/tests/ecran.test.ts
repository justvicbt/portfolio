import { beforeEach, describe, expect, it, test } from 'vitest'
import { type Adresse, accueil, ecrireAdresse, langueDe, lireAdresse, lirePlan, pageDe } from '../src/adresse.ts'
import { poser, t } from '../src/langue.ts'
import { en } from '../src/langues/en.tsx'
import { de, fr } from '../src/langues/fr.tsx'
import { type Plan, type Resultat, arrets, lireCourse, place, preparerPilote, refus, simuler } from '../src/moteur/index.ts'
import { comparables, heures, passages, situer, suivreEcart, tourDeDepart, voiture } from '../src/piste.ts'
import { ajouter, bornes, changerGomme, deplacer, dessinable, espacer } from '../src/plan.ts'
import { arrondirEnsemble, encreSur, entier, famille, issues, phrase, phraseEcart, phraseRetard, pourcent, sansCodes, secondes, signe } from '../src/textes.ts'
import { absente, fichierCourse, fichiers, nommer, parite } from './lire.ts'

beforeEach(() => poser(fr))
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
    expect(ecrireAdresse(a, 'fr')).toBe('/2026/austin?pilote=ALO&plan=S1-M29-S42a3&arret=normal')
    expect(ecrireAdresse(a, 'en')).toBe('/en/2026/austin?pilote=ALO&plan=S1-M29-S42a3&arret=normal')
    for (const langue of ['fr', 'en'] as const) expect(lire(ecrireAdresse(a, langue))).toEqual(a)
  })
  it("choisit la langue, et rien d'autre ne la choisit", () => {
    for (const url of ['/en', '/en/', '/en/races', '/en/2025/suzuka', '/en/nimporte']) expect(langueDe(url), url).toBe('en')
    for (const url of ['/', '/courses', '/2025/suzuka', '/english', '/nimporte']) expect(langueDe(url), url).toBe('fr')
    expect([lire('/en').course, lire('/en').pilote]).toEqual([lire('/').course, lire('/').pilote])
  })
  it('trouve la même page dans les deux langues', () => {
    expect(['/', '/2025/suzuka', '/courses', '/fiabilite', '/methode/'].map(pageDe)).toEqual(['rejouer', 'rejouer', 'courses', 'fiabilite', 'methode'])
    expect(['/en', '/en/2025/suzuka', '/en/races', '/en/accuracy', '/en/method/'].map(pageDe)).toEqual(['rejouer', 'rejouer', 'courses', 'fiabilite', 'methode'])
    for (const url of ['/en/courses', '/races', '/en/2025', '/en/en', '/nimporte']) expect(pageDe(url), url).toBeNull()
  })
  it.each(['', 'M1-', 'M1-X20', 'M1-H200', 'M-H20', '<script>'])('ignore un plan illisible : %s', (t) => expect(lirePlan(t)).toBeNull())
  it('un plan lisible mais absurde ne se dessine pas', () => {
    for (const t of ['M2-H20', 'M1-H20-M20', 'M1-H60', 'M1-H0']) expect(dessinable(lirePlan(t)!, 53), t).toBe(false)
    expect(dessinable(lirePlan('M1-H53')!, 53)).toBe(true)
  })
})

describe('libellés au-dessus des bandes', () => {
  it('ne se touchent jamais, gardent leur ordre et restent entre les bords', () => {
    expect(espacer([10, 100], [20, 20], 300)).toEqual([10, 100])
    expect(espacer([100, 104, 110], [16, 36, 16], 300)).toEqual([100, 122, 164])
    expect(espacer([270, 280], [16, 36], 300)).toEqual([242, 264])
    expect(espacer([], [], 300)).toEqual([])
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
    expect(phraseRetard('Norris', r)).toBe('Il finit avec un tour de retard dans 77\u00a0% des simulations.')
    expect(phraseRetard('Norris', resultat([[8, 1]]))).toBeNull()
  })
  it.each([['fr', fr], ['en', en]] as const)('cite toujours un côté qui atteint 1 %%, favorable ou non : %s', (langue, textes) => {
    poser(textes)
    const mots = langue === 'fr' ? { mieux: /fait mieux/, moins: /moins bien/, perdue: /perdue?/, garde: /gardée?/ } : { mieux: /higher/, moins: /lower/, perdue: /lost/, garde: /kept/ }
    const verifier = (r: Resultat, reelle: number, ou: string) => {
      const s = phrase('X', r, reelle)
      const { mieux, pareil, moins } = issues(r, reelle)
      const cite = [[mieux, mots.mieux], [moins, reelle === 1 ? mots.perdue : mots.moins]] as const
      for (const [part, motif] of cite) expect(motif.test(s), `${ou} : ${s}`).toBe(part >= 0.01)
      if ((mieux < 0.01 || moins < 0.01) && pareil >= 0.01) expect(s, ou).toMatch(mots.garde)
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
    expect(fr.phrase.retard('X', 2, 1, '77 %')).toBe("Il finit avec deux tours de retard au lieu d'un tour dans 77 % des simulations.")
    expect(fr.phrase.retard('X', 0, 1, '77 %')).toBe("Il finit dans le même tour que le premier au lieu d'un tour de retard dans 77 % des simulations.")
    expect(en.phrase.retard('X', 2, 1, '77%')).toBe('X finishes two laps down instead of one in 77% of simulations.')
    expect(en.phrase.retard('X', 0, 1, '77%')).toBe('X finishes on the lead lap instead of one lap down in 77% of simulations.')
  })
  it('écrit les nombres et les noms', () => {
    expect([signe(4.23), signe(-0.12), signe(-0.04)]).toEqual(['+4,2', '−0,1', '0,0'])
    expect([pourcent(0.003), pourcent(0.998), pourcent(1)]).toEqual(['moins de 1\u00a0%', 'plus de 99\u00a0%', '100\u00a0%'])
    expect([famille('Lando NORRIS', 'NOR'), famille('Nico HULKENBERG', 'HUL'), famille(null, 'XXX')]).toEqual(['Norris', 'Hülkenberg', 'XXX'])
    expect([de('Norris'), de('Albon')]).toEqual(['de Norris', "d'Albon"])
    poser(en)
    expect([signe(4.23), secondes(2), pourcent(0.32), pourcent(0.003), entier(1000)]).toEqual(['+4.2', '2.0\u00a0s', '32%', 'less than 1%', '1,000'])
    expect([1, 2, 3, 4, 11, 12, 13, 21, 22].map(t.rang)).toEqual(['1st', '2nd', '3rd', '4th', '11th', '12th', '13th', '21st', '22nd'])
    expect([t.jour('2025-04-06'), fr.jour('2025-06-01')]).toEqual(['6 April', '1er juin'])
    expect(sansCodes('décalé par PIA, COL', [{ code: 'PIA', nom: 'Oscar PIASTRI' }])).toBe('décalé par Piastri, COL')
  })
  it('dit simplement les raisons du Python et du moteur, et laisse passer celles qui sont nouvelles', () => {
    const dire = (r: string) => fr.raison(sansCodes(r, pilotes))
    const pilotes = [{ code: 'PIA', nom: 'Oscar PIASTRI' }, { code: 'ALB', nom: 'Alexander ALBON' }]
    expect(dire("l'usure d'une gomme au moins est mal mesurée")).toBe("l'usure d'au moins une gomme est mal mesurée")
    expect(dire("relais trop long, personne n'a dépassé 30 tours en dur ce jour-là")).toBe("ce relais est trop long, personne n'a dépassé 30 tours en dur ce jour-là")
    expect(dire('18 pilotes : des tours manquent dans les données')).toBe('18 pilotes : il manque des tours dans les données')
    expect(dire('une raison encore inconnue')).toBe('une raison encore inconnue')
    expect(dire('décalé par ALB')).toBe("à cause du reclassement d'Albon")
    expect(dire('décalé par PIA, ALB')).toBe("à cause du reclassement de Piastri et d'Albon")
    expect(dire('ALB : abandon, mais classé devant')).toBe('Albon a abandonné, mais reste classé devant')
    expect(dire('PIA, ALB : abandon, mais classé devant')).toBe('Piastri et Albon ont abandonné, mais restent classés devant')
    expect(dire("0,003 s entre PIA et ALB dans nos heures, 0,196 s à l'officiel"))
      .toBe("0,003 s entre Piastri et Albon d'après les heures de passage, 0,196 s au classement officiel")
    expect(dire('sanction probable après enquête (yellow flag infringement), sans écart officiel pour la chiffrer'))
      .toBe('sanction probable après enquête pour drapeaux jaunes non respectés, sans écart officiel pour la chiffrer')
    expect(dire('1 tour de moins au classement officiel, après enquête (an unknown motive)')).toBe('1 tour de moins au classement officiel, après enquête')
    expect([fr.place(1), fr.place(2)]).toEqual(['1re place', '2e place'])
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
  test("la course s'ouvre là où le pilote et le peloton roulent, sans drapeau rouge", () => {
    const mauvais = fichiers.flatMap((f) => {
      const { pilotes } = fichierCourse(f.replace('.json', ''))
      const voitures = new Map(pilotes.map((p) => [p.code, voiture(heures(p), passages(p), p.etat_piste)]))
      return pilotes.flatMap((p) => {
        const v = voitures.get(p.code)!
        if (!v.T.some(Number.isFinite)) return []
        const premier = v.T.findIndex((t) => Number.isFinite(t))
        const n = tourDeDepart(([...passages(p)][0] ?? v.T.length >> 1) + 2, premier, v, p.etat_piste, pilotes.filter((q) => q !== p).map((q) => voitures.get(q.code)!))
        const bon = Number.isFinite(v.T[n]) && situer(v, v.T[n])?.auxStands === false && p.etat_piste[n - 1] !== 'R' && p.etat_piste[n] !== 'R'
        return bon ? [] : [`${f} ${p.code} ${n}`]
      })
    })
    // Bearman, Zandvoort 2026 : trois tours, puis le drapeau rouge. Un cas pareil dans une nouvelle course ne doit pas la bloquer.
    const pilotes = fichiers.reduce((s, f) => s + fichierCourse(f.replace('.json', '')).pilotes.length, 0)
    expect(mauvais.length / pilotes, mauvais.join()).toBeLessThan(0.01)
  })
  test('un pilote sans aucun tour a toujours une phrase, même pour une raison nouvelle', () => {
    const raisons = ['abandon', "n'a pas pris le départ", 'une raison nouvelle', null]
    expect(raisons.map((r) => fr.phrase.sansTour('X', r))).toEqual(['X a abandonné au premier tour.', "X n'a pas pris le départ.", ...Array(2).fill("X n'a bouclé aucun tour.")])
    expect(raisons.map((r) => en.phrase.sansTour('X', r))).toEqual(['X retired on the first lap.', 'X did not start.', ...Array(2).fill('X did not complete a lap.')])
  })
})
