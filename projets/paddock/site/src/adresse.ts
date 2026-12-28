import publication from '../publication.json' with { type: 'json' }
import type { Gomme, Plan, Train } from './moteur/index.ts'

/** Le scénario affiché, entier dans l'adresse : /2025/suzuka?pilote=NOR&plan=M1-H18 */
export interface Adresse {
  course: string
  pilote: string | null
  /** null : la vraie course. */
  plan: Plan | null
  /** Les arrêts ratés sont refaits à la perte normale. */
  normal: boolean
}

const SUZUKA = { course: '2025-suzuka', pilote: 'NOR' }
/** Suzuka si elle est publiée, sinon la première course de site/publication.json. */
export const accueil = (courses: string | string[]): { course: string; pilote: string | null } =>
  typeof courses === 'string' || courses.includes(SUZUKA.course) ? SUZUKA : { course: courses[0], pilote: null }
const ACCUEIL = accueil(publication.courses)
const COURSE = /^\/(\d{4})\/([a-z0-9-]+)\/?$/
/** L'écran Rejouer : l'accueil, ou une course. Les autres pages ont chacune leur adresse dans main.tsx. */
export const estRejouer = (chemin: string) => chemin === '/' || COURSE.test(chemin)
/** Gomme, premier tour, puis l'âge du train s'il n'est pas neuf. */
const TRAIN = /^([SMHIW])(\d{1,2})(?:a(\d{1,2}))?$/

export function lirePlan(texte: string | null): Plan | null {
  const trains = texte?.split('-').map((t) => TRAIN.exec(t))
  if (!trains?.length || trains.includes(null)) return null
  return trains.map((m): Train => [Number(m![2]), m![1] as Gomme, Number(m![3] ?? 0)])
}

export const ecrirePlan = (plan: Plan) => plan.map(([debut, gomme, age]) => `${gomme}${debut}${age ? `a${age}` : ''}`).join('-')

export function lireAdresse(url: URL): Adresse {
  const chemin = COURSE.exec(url.pathname)
  const q = url.searchParams
  return {
    course: chemin ? `${chemin[1]}-${chemin[2]}` : ACCUEIL.course,
    pilote: q.get('pilote') ?? (chemin ? null : ACCUEIL.pilote),
    plan: lirePlan(q.get('plan')),
    normal: q.get('arret') === 'normal',
  }
}

export function ecrireAdresse({ course, pilote, plan, normal }: Adresse): string {
  const q = new URLSearchParams()
  if (pilote) q.set('pilote', pilote)
  if (plan) q.set('plan', ecrirePlan(plan))
  if (normal) q.set('arret', 'normal')
  return `/${course.slice(0, 4)}/${course.slice(5)}${q.size ? `?${q}` : ''}`
}
