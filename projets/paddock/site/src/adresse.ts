import publication from '../publication.json' with { type: 'json' }
import type { Gomme, Plan, Train } from './moteur/index.ts'

export const DEPOT = 'https://github.com/justvicbt/portfolio'
export const PROJET = `${DEPOT}/tree/main/projets/paddock`
export const LICENCE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'

export type Langue = 'fr' | 'en'
export type Page = 'rejouer' | 'courses' | 'fiabilite' | 'methode'
/** L'adresse de chaque page dans chaque langue. L'écran Rejouer est aussi à l'adresse de chaque course. */
export const PAGES: Record<Page, Record<Langue, string>> = {
  rejouer: { fr: '/', en: '/en' },
  courses: { fr: '/courses', en: '/en/races' },
  fiabilite: { fr: '/fiabilite', en: '/en/accuracy' },
  methode: { fr: '/methode', en: '/en/method' },
}
/** C'est l'adresse qui décide de la langue, jamais le navigateur. */
export const langueDe = (chemin: string): Langue => (/^\/en(\/|$)/.test(chemin) ? 'en' : 'fr')

/** Le scénario affiché, entier dans l'adresse : /2025/suzuka?pilote=NOR&plan=M1-H18, ou la même après /en. */
export interface Adresse {
  course: string
  pilote: string | null
  /** null : la vraie course. */
  plan: Plan | null
  /** Les arrêts ratés sont refaits à la perte normale. */
  normal: boolean
}

const SUZUKA = '2025-suzuka'
/** site/publication.json : "toutes" ou une liste, puis les courses retirées. */
export interface Publication { courses: string | string[]; sauf?: string[] }
/** Suzuka 2025 si elle est publiée, sinon une autre course publiée. */
export function accueil({ courses, sauf = [] }: Publication): { course: string; pilote: string | null } {
  const ordre = typeof courses === 'string' ? [SUZUKA, '2026-suzuka', '2025-monza'] : [...courses.filter((c) => c === SUZUKA), ...courses]
  const course = ordre.find((c) => !sauf.includes(c))!
  return { course, pilote: course === SUZUKA ? 'NOR' : null }
}
const ACCUEIL = accueil(publication)
const COURSE = /^(?:\/en)?\/(\d{4})\/([a-z0-9-]+)\/?$/
/** null : la page n'existe pas. */
export function pageDe(chemin: string): Page | null {
  if (COURSE.test(chemin)) return 'rejouer'
  const nu = chemin.replace(/(.)\/$/, '$1')
  return (Object.keys(PAGES) as Page[]).find((p) => Object.values(PAGES[p]).includes(nu)) ?? null
}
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

export function ecrireAdresse({ course, pilote, plan, normal }: Adresse, langue: Langue): string {
  const q = new URLSearchParams()
  if (pilote) q.set('pilote', pilote)
  if (plan) q.set('plan', ecrirePlan(plan))
  if (normal) q.set('arret', 'normal')
  return `${langue === 'en' ? '/en' : ''}/${course.slice(0, 4)}/${course.slice(5)}${q.size ? `?${q}` : ''}`
}
