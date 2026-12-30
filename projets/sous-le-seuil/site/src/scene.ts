import { DESACTIVE, type Donnees, type Reseau, parCran, parJour } from './moteur/index.ts'

/** Où va chaque chose dans la scène. Rien ici ne dépend du seuil : tirer le curseur ne fait que décaler ce qui est dessous. */

export type Format = 'etroit' | 'moyen' | 'large'

export interface Cotes {
  format: Format
  marge: number
  /** Largeur de la scène, entre les marges. */
  largeur: number
  axe: number
  gauche: number
  droite: number
  /** Un dessin, et son pas. */
  cote: number
  pas: number
  parLigne: number
  /** La bande du curseur, et l'air de chaque côté. */
  bande: number
  air: number
  poignee: number
  xPoignee: number
  xNombre: number
  xCarres: number
  /** Les carrés vont jusqu'au bord de l'écran. */
  lCarres: number
  carre: number
  pasCarre: number
}

export function coter(ecran: number): Cotes {
  const etroit = ecran < 820
  const marge = etroit ? 16 : ecran < 1200 ? 32 : ecran > 1720 ? Math.floor((ecran - 1592) / 2) : 64
  const largeur = ecran - 2 * marge
  const axe = etroit ? 74 : 128
  const gauche = Math.floor((largeur - axe) * (etroit ? 0.56 : 0.5))
  const pas = etroit ? 15 : 27
  const poignee = Math.min(largeur, etroit ? 254 : 288)
  const xNombre = gauche + axe
  const xCarres = xNombre + (etroit ? 34 : 50) + 8
  return {
    format: etroit ? 'etroit' : ecran < 1100 ? 'moyen' : 'large',
    marge, largeur, axe, gauche, droite: largeur - axe - gauche,
    cote: pas - 2, pas, parLigne: Math.floor(gauche / pas),
    bande: etroit ? 60 : 58, air: etroit ? 14 : 16,
    poignee, xPoignee: Math.round(Math.max(0, Math.min(largeur - poignee, gauche + axe / 2 - poignee / 2))),
    xNombre, xCarres, lCarres: Math.max(10, ecran - marge - xCarres),
    carre: etroit ? 3.4 : 4, pasCarre: etroit ? 5 : 6,
  }
}

const CARRES_PAR_COLONNE = 4

function carres(debut: number, fin: number, haut: number, { lCarres, carre, pasCarre }: Cotes): string {
  const max = Math.min(fin, CARRES_PAR_COLONNE * (Math.ceil(lCarres / pasCarre) + 1))
  let trace = ''
  for (let i = debut; i < max; i++) {
    trace += `M${Math.floor(i / CARRES_PAR_COLONNE) * pasCarre} ${haut + (i % CARRES_PAR_COLONNE) * pasCarre}h${carre}v${carre}h-${carre}z`
  }
  return trace
}

export interface Rang {
  /** Nombre de crans franchis. 0 : jamais signalé par ce scénario. */
  crans: number
  y: number
  hauteur: number
  parJour: number
  reseaux: number
  utiles: string
  vains: string
}

export interface Disposition {
  /** Du plus strict au plus permissif, puis ceux que le scénario ne voit jamais. */
  rangs: Rang[]
  /** Par rang de réseau. */
  places: { x: number; y: number; crans: number }[]
  /** Pour chaque cran du curseur : où passe la ligne. */
  bornes: number[]
  hauteur: number
}

export function disposer(d: Donnees, scenario: number, c: Cotes): Disposition {
  const etroit = c.format === 'etroit'
  const lots: Reseau[][] = Array.from({ length: DESACTIVE + 1 }, () => [])
  for (const r of d.reseaux) lots[r.crans[scenario]].push(r)
  const lignes = lots.map((l) => Math.max(1, Math.ceil(l.length / c.parLigne)))
  const pleine = (n: number) => n * c.pas + 6
  const occupee = lignes.reduce((s, n) => s + (n > 1 ? pleine(n) : 0), 0)
  const simple = Math.max(etroit ? 21 : 27, Math.min(32, ((etroit ? 500 : 430) - occupee) / lignes.filter((n) => n === 1).length))
  const hauteurs = lignes.map((n) => (n > 1 ? pleine(n) : simple))
  // À côté des réseaux jamais signalés viennent une phrase et un bouton.
  if (!etroit) hauteurs[0] = Math.max(hauteurs[0], 118)

  const effectifs = parCran(d, scenario)
  const rangs: Rang[] = []
  const places: Disposition['places'] = []
  const bornes = Array<number>(DESACTIVE + 1).fill(0)
  let y = 0
  for (let crans = DESACTIVE; crans >= 0; crans--) {
    const hauteur = hauteurs[crans]
    const jour = crans ? parJour(d, effectifs.dossiers[crans]) : 0
    const bons = crans ? Math.min(jour, parJour(d, effectifs.utiles[crans])) : 0
    const haut = Math.round((hauteur - CARRES_PAR_COLONNE * c.pasCarre + c.pasCarre - c.carre) / 2)
    rangs.push({ crans, y, hauteur, parJour: jour, reseaux: lots[crans].length, utiles: carres(0, bons, haut, c), vains: carres(bons, jour, haut, c) })
    const debut = y + (hauteur - lignes[crans] * c.pas) / 2
    lots[crans].forEach((r, j) => {
      places[r.rang] = { x: c.gauche - ((j % c.parLigne) + 1) * c.pas, y: Math.round(debut + Math.floor(j / c.parLigne) * c.pas), crans }
    })
    y += hauteur
    if (crans) bornes[crans - 1] = y
  }
  return { rangs, places, bornes, hauteur: y + c.bande + c.air + 10 }
}

/** Un rang est sous le seuil quand le curseur est plus strict que lui. */
export const dessous = (crans: number, cran: number): boolean => crans <= cran

/** Le cran dont la ligne est la plus proche. */
export const cranLePlusProche = (bornes: number[], y: number): number =>
  bornes.reduce((mieux, b, cran) => (Math.abs(b - y) < Math.abs(bornes[mieux] - y) ? cran : mieux), 0)
