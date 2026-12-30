import { DESACTIVE, type Donnees, type Reglage, memes } from './moteur/index.ts'

export const DEPOT = 'https://github.com/justvicbt/portfolio'
export const PROJET = `${DEPOT}/tree/main/projets/sous-le-seuil`
export const DOCS = `${DEPOT}/blob/main/projets/sous-le-seuil/docs`
export const ARTICLE = 'https://arxiv.org/abs/2306.16424'
export const CDLA = 'https://cdla.dev/sharing-1-0/'
/** Posés à côté des fichiers qu'ils couvrent. */
export const TEXTE_CDLA = '/donnees/LICENCE-CDLA-Sharing-1.0.txt'
export const TEXTE_OFL = '/LICENCE-Archivo-OFL.txt'

export type Page = 'regler' | 'fiabilite' | 'methode'
export type Langue = 'fr' | 'en'
export const LANGUES: Langue[] = ['fr', 'en']
export const PAGES: Record<Page, Record<Langue, string>> = {
  regler: { fr: '/', en: '/en' },
  fiabilite: { fr: '/fiabilite', en: '/en/reliability' },
  methode: { fr: '/methode', en: '/en/method' },
}
/** C'est l'adresse qui décide de la langue, jamais le navigateur. */
export const langueDe = (chemin: string): Langue => (/^\/en(\/|$)/.test(chemin) ? 'en' : 'fr')
/** null : la page n'existe pas. */
export const pageDe = (chemin: string): Page | null =>
  (Object.keys(PAGES) as Page[]).find((p) => PAGES[p][langueDe(chemin)] === chemin.replace(/(.)\/$/, '$1')) ?? null

/** Dans l'ordre des scénarios du fichier de données. */
const CLES = ['montant', 'dispersion', 'collecte', 'passage']
const NON = 'non'
/** Compte de passage : le plus parlant, celui de l'arrivée. */
const DEPART = 3

export interface Etat {
  reglage: Reglage
  /** Le scénario affiché. */
  scenario: number
}

/** /?montant=non&dispersion=12&collecte=8&passage=5000&voir=dispersion, ou la même après /en. Un seuil absent garde sa valeur retenue. */
export function lireAdresse(url: URL, { crans, retenu }: Pick<Donnees, 'crans' | 'retenu'>): Etat {
  const defaut: Etat = { reglage: retenu, scenario: DEPART }
  const lus = CLES.map((cle, i) => {
    const texte = url.searchParams.get(cle)
    if (texte === null) return retenu[i]
    return texte === NON ? DESACTIVE : crans[i].findIndex((c) => String(c) === texte)
  })
  const voir = url.searchParams.get('voir')
  const scenario = voir === null ? DEPART : CLES.indexOf(voir)
  return lus.includes(-1) || scenario < 0 ? defaut : { reglage: lus as unknown as Reglage, scenario }
}

/** Au départ, l'adresse reste nue. */
export function ecrireAdresse({ reglage, scenario }: Etat, { crans, retenu }: Pick<Donnees, 'crans' | 'retenu'>, langue: Langue): string {
  const q = new URLSearchParams()
  if (!memes(reglage, retenu)) CLES.forEach((cle, i) => q.set(cle, String(crans[i][reglage[i]] ?? NON)))
  if (scenario !== DEPART) q.set('voir', CLES[scenario])
  return PAGES.regler[langue] + (q.size ? `?${q}` : '')
}
