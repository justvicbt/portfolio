import type { FichierCourse, FichierPilote } from './moteur/index.ts'
import { mediane } from './moteur/nombres.ts'

const VOISINS = 4

/** Heures à la fin de chaque tour ; la ligne 0 est le départ, NaN si les premiers tours manquent. */
export function heures(p: FichierPilote): Float64Array {
  return Float64Array.from([p.passages[0] == null ? NaN : 0, ...p.passages.map((t) => t ?? NaN)])
}

/** Tours d'entrée aux stands, d'après les passages relevés. */
export function passages(p: FichierPilote): Set<number> {
  const out = new Set<number>()
  for (let n = 1; n <= p.stands.length; n++) if (p.stands[n - 1] === '1' && p.stands[n] === '1' && !out.has(n - 1)) out.add(n)
  return out
}

/**
 * Tours où l'écart entre deux pilotes se lit sans leurs arrêts : autant d'arrêts finis des deux côtés et aucun en cours, ou plus
 * aucun arrêt à venir. Le reste du temps, l'écart contient un arrêt que l'autre n'a pas encore fait.
 */
export function comparables(arretsA: Iterable<number>, arretsB: Iterable<number>, tours: number): boolean[] {
  const [a, b] = [[...arretsA], [...arretsB]]
  const dernier = Math.max(...a, ...b, 0)
  const finis = (v: number[], n: number) => v.filter((e) => e < n).length
  return Array.from({ length: tours + 1 }, (_, n) => n > dernier || (finis(a, n) === finis(b, n) && a.includes(n) === b.includes(n)))
}

/** Ce qui sépare « Vous » du vrai pilote : des secondes d'avance, ou les arrêts que le vrai a faits en plus. */
export type EcartVous = { avance: number } | { arrets: number }

/**
 * L'écart entre « Vous » et le vrai pilote à l'instant u, compté en tours du vrai pilote ; null s'il ne se lit pas : drapeau rouge,
 * plus d'un tour d'écart, un arrêt en cours. Entre deux passages sur la ligne, il glisse de l'un à l'autre.
 */
export function suivreEcart(reel: { T: Float64Array; arrets: number[] }, vous: { T: Float64Array; arrets: number[] }, etat: string): (u: number) => EcartVous | null {
  const fin = reel.T.length - 1
  const ok = comparables(vous.arrets, reel.arrets, fin)
  const ecarts = reel.T.map((t, n) => t - (vous.T[n] ?? NaN))
  const tour = mediane(reel.T.map((t, n) => t - (reel.T[n - 1] ?? NaN)))
  const faits = (arrets: number[], n: number) => arrets.filter((e) => e <= n).length
  return (u) => {
    const [n, suivant] = [Math.min(Math.floor(u), fin), Math.min(Math.ceil(u), fin)]
    if (etat[Math.max(suivant, 1) - 1] === 'R') return null
    if (!ok[n]) {
      const arrets = faits(reel.arrets, n) - faits(vous.arrets, n)
      return arrets ? { arrets } : null
    }
    const avance = ecarts[n] + (u - n) * ((ok[suivant] ? ecarts[suivant] : ecarts[n]) - ecarts[n])
    return Math.abs(avance) < tour ? { avance } : null
  }
}

/** De quoi placer une voiture à toute heure. */
export interface Voiture {
  T: Float64Array
  /** Secondes où elle roule vraiment dans le tour n ; le reste se passe aux stands. */
  roule: Float64Array
  entrees: Set<number>
}

export function voiture(T: Float64Array, entrees: Set<number>, etat: string): Voiture {
  const duree = T.map((t, n) => (n ? t - T[n - 1] : NaN))
  const arretee = (n: number) => entrees.has(n) || entrees.has(n - 1) || etat[n - 1] === 'R'
  const libres = duree.map((d, n) => (arretee(n) ? NaN : d))
  const normal = mediane(libres)
  const roule = duree.map((d, n) => {
    if (!arretee(n)) return d
    const proche = mediane(libres.slice(Math.max(n - VOISINS, 0), n + VOISINS + 1))
    return Math.min(d, [proche, normal].find(Number.isFinite) ?? d)
  })
  return { T, roule, entrees }
}

/** Le tour en cours à l'heure t. */
export function tourA(T: Float64Array, t: number): number {
  let n = 1
  while (n < T.length && !(T[n] >= t)) n++
  return n
}

/** Fraction du tour parcourue à l'heure t ; null si la voiture n'est pas en course. */
export function situer({ T, roule, entrees }: Voiture, t: number): { fraction: number; auxStands: boolean } | null {
  const n = tourA(T, t)
  if (n >= T.length || !(T[n - 1] <= t)) return null
  const ecoule = t - T[n - 1]
  const attente = T[n] - T[n - 1] - roule[n]
  const sortie = entrees.has(n - 1)
  const avance = sortie ? ecoule - attente : ecoule
  return { fraction: Math.min(Math.max(avance / roule[n], 0), 1), auxStands: attente > 0 && (avance < 0 || avance > roule[n]) }
}

export interface Trace {
  chemin: string
  point: (fraction: number) => [x: number, y: number]
}

/**
 * Le circuit dans un cadre donné, couché s'il est bien plus haut que large. Les points ne sont pas réguliers dans le temps : la
 * vitesse donne le temps de chacun.
 */
export function lireTrace(trace: FichierCourse['trace'], largeur: number, hauteur: number, marge: number): Trace {
  const etendue = (k: 0 | 1) => Math.max(...trace.map((p) => p[k])) - Math.min(...trace.map((p) => p[k]))
  const couche = etendue(1) > 1.2 * etendue(0)
  const [xs, ys] = [trace.map((p) => p[couche ? 1 : 0]), trace.map((p) => (couche ? -p[0] : p[1]))]
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)]
  const echelle = Math.min((largeur - 2 * marge) / (x1 - x0), (hauteur - 2 * marge) / (y1 - y0))
  const X = xs.map((x) => largeur / 2 + (x - (x0 + x1) / 2) * echelle)
  const Y = ys.map((y) => hauteur / 2 - (y - (y0 + y1) / 2) * echelle)
  const moyenne = trace.reduce((s, p) => s + (p[2] ?? 0), 0) / trace.filter((p) => p[2] !== null).length
  const suivant = (i: number) => (i + 1) % trace.length
  const cumul = [0]
  trace.forEach((p, i) => {
    const j = suivant(i)
    const vitesse = Math.max(((p[2] ?? moyenne) + (trace[j][2] ?? moyenne)) / 2, 30)
    cumul.push(cumul[i] + Math.hypot(xs[j] - xs[i], ys[j] - ys[i]) / vitesse)
  })
  const total = cumul[trace.length]
  return {
    chemin: `M${X.map((x, i) => `${x.toFixed(1)} ${Y[i].toFixed(1)}`).join('L')}Z`,
    point(fraction) {
      const vise = fraction * total
      let [bas, haut] = [0, trace.length - 1]
      while (bas < haut) {
        const milieu = (bas + haut + 1) >> 1
        if (cumul[milieu] <= vise) bas = milieu
        else haut = milieu - 1
      }
      const [j, part] = [suivant(bas), (vise - cumul[bas]) / (cumul[bas + 1] - cumul[bas] || 1)]
      return [X[bas] + part * (X[j] - X[bas]), Y[bas] + part * (Y[j] - Y[bas])]
    },
  }
}

/** Un nom à écrire près d'un point, par ordre d'importance. rayon : du point ; largeur : du texte. */
export interface Nom {
  cle: string
  x: number
  y: number
  rayon: number
  largeur: number
}

export interface Cadre {
  largeur: number
  hauteur: number
  /** Hauteur d'une ligne de texte. */
  ligne: number
}

/** Autour du point, au-dessus d'abord, puis un peu plus loin. À partir du rang LOIN, il faut un trait de rappel. */
export const LOIN = 8
const COTES = [1, 1.9].flatMap((loin) => [[0, -1], [0, 1], [1, 0], [-1, 0], [1, -1], [-1, -1], [1, 1], [-1, 1]].map(([dx, dy], i) => ({ dx, dy, loin, i })))

/**
 * Centre de chaque nom, ou null s'il n'a pas de place : deux noms ne se superposent jamais. À choix égal, un nom garde le côté
 * qu'il avait (avant), pour ne pas sauter d'une image à l'autre, et évite de couvrir un point, nommé ou non.
 */
export function placerNoms(noms: Nom[], cadre: Cadre, points: Iterable<{ x: number; y: number }> = noms, avant = new Map<string, number>()):
  Map<string, { x: number; y: number; cote: number } | null> {
  const obstacles = [...points]
  const out = new Map<string, { x: number; y: number; cote: number } | null>()
  const poses: { x: number; y: number; largeur: number }[] = []
  for (const { cle, x, y, rayon, largeur } of noms) {
    let choix: { x: number; y: number; cote: number } | null = null
    let meilleur = Infinity
    COTES.forEach(({ dx, dy, loin, i }, cote) => {
      const centre = { x: x + dx * (rayon + largeur / 2 + 2) * loin, y: y + dy * (rayon + cadre.ligne / 2) * loin }
      const horsCadre = Math.abs(centre.x - cadre.largeur / 2) > (cadre.largeur - largeur) / 2
        || Math.abs(centre.y - cadre.hauteur / 2) > (cadre.hauteur - cadre.ligne) / 2
      if (horsCadre || poses.some((p) => Math.abs(p.x - centre.x) < (p.largeur + largeur) / 2 && Math.abs(p.y - centre.y) < cadre.ligne)) return
      const couverts = obstacles.filter((p) => Math.abs(p.x - centre.x) < largeur / 2 + 4 && Math.abs(p.y - centre.y) < cadre.ligne / 2 + 4).length
      const cout = couverts * 3 + (loin > 1 ? 2 : 0) + i * 0.1 - (avant.get(cle) === cote ? 1.5 : 0)
      if (cout < meilleur) [choix, meilleur] = [{ ...centre, cote }, cout]
    })
    out.set(cle, choix)
    if (choix) poses.push({ ...(choix as { x: number; y: number }), largeur })
  }
  return out
}
