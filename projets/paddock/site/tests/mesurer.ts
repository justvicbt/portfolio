/** Temps de calcul de 1 000 tirages : npm run mesurer. */
import { type Plan, lireCourse, preparerPilote, simuler } from '../src/moteur/index.ts'
import { fichierCourse, nommer, parite } from './lire.ts'

const PASSES = 7
const ms = (x: number) => `${x.toFixed(1)} ms`
const milieu = (v: number[]) => [...v].sort((a, b) => a - b)[v.length >> 1]
function chrono(f: () => void): number {
  const t = performance.now()
  f()
  return performance.now() - t
}

// En premier, avant que le moteur JavaScript n'ait optimisé le code : c'est ce que vit un visiteur au premier geste.
const suzuka = fichierCourse('2025-suzuka')
const plan: Plan = [[1, 'M', 0], [18, 'H', 0]]
console.log(`Suzuka 2025, Norris, premier calcul, lecture comprise : ${ms(chrono(() => simuler(preparerPilote(lireCourse(suzuka), 'NOR'), plan)))}`)

const mesures = parite().map((c) => {
  const p = preparerPilote(lireCourse(fichierCourse(c.course)), c.pilote)
  return { nom: nommer(c), calcul: milieu(Array.from({ length: PASSES }, () => chrono(() => simuler(p, c.plan, { normal: c.normal })))) }
})
const lent = mesures.reduce((a, b) => (b.calcul > a.calcul ? b : a))
console.log(`${mesures.length} scénarios de 1 000 tirages, médiane de ${PASSES} passes : ${ms(milieu(mesures.map((m) => m.calcul)))}`)
console.log(`le plus lent : ${ms(lent.calcul)}, ${lent.nom}`)
