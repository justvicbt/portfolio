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

/** Fraction du tour parcourue à l'heure t ; null si la voiture n'est pas en course. */
export function situer({ T, roule, entrees }: Voiture, t: number): { fraction: number; auxStands: boolean } | null {
  let n = 1
  while (n < T.length && !(T[n] >= t)) n++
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
