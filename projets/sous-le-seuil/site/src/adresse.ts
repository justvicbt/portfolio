import { DESACTIVE, type Donnees, type Reglage, memes } from './moteur/index.ts'

const DEPOT = 'https://github.com/justvicbt/portfolio'
export const LIRE_LE_TEST = `${DEPOT}/blob/main/projets/sous-le-seuil/docs/test/lecture.md`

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

/** /?montant=non&dispersion=12&collecte=8&passage=5000&voir=dispersion. Un seuil absent garde sa valeur retenue. */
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
export function ecrireAdresse({ reglage, scenario }: Etat, { crans, retenu }: Pick<Donnees, 'crans' | 'retenu'>): string {
  const q = new URLSearchParams()
  if (!memes(reglage, retenu)) CLES.forEach((cle, i) => q.set(cle, String(crans[i][reglage[i]] ?? NON)))
  if (scenario !== DEPART) q.set('voir', CLES[scenario])
  return q.size ? `/?${q}` : '/'
}
