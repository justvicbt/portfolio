import type { Course, Parametres } from './course.ts'
import { cholesky } from './nombres.ts'

export const TRAINS_MAX = 8
export const FENETRES_MAX = 8

/** Les nombres au hasard d'une simulation, avant mise à l'échelle. pertes : rang de l'arrêt mesuré, à partir de 0. */
export interface Hasard {
  m: number[]
  pertes: number[]
  aleas: number[]
  duel: number[]
  hasard: number[]
  file: number[]
}

/** Une simulation : un jeu de paramètres et de coups du sort. */
export interface Tirage {
  m: number[]
  pertes: number[]
  /** Écart de niveau de chaque train choisi. */
  aleas: number[]
  duel: number[]
  /** Un nombre uniforme par rival : il est passé quand la survie du duel tombe dessous. */
  hasard: number[]
  /** Erreur sur l'heure d'entrée dans la file, en s, par fenêtre neutralisée. */
  file: number[]
}

export function central(par: Parametres, rivaux: number): Tirage {
  const zeros = Array<number>(TRAINS_MAX).fill(0)
  return {
    m: par.modele.moyenne, pertes: zeros.map(() => par.perteMediane), aleas: zeros, duel: par.duel,
    hasard: Array<number>(rivaux).fill(0.5), file: Array<number>(FENETRES_MAX).fill(0),
  }
}

/** Met les nombres au hasard à l'échelle de la course ; largeur écarte tout sauf les duels et la file. */
export function echelonner(par: Parametres): (h: Hasard) => Tirage {
  const { moyenne, estimes, covariance, tau, largeur, sigma_file } = par.modele
  const L = cholesky(covariance)
  const Lduel = cholesky(par.duelCovariance)
  const produit = (A: number[][], i: number, z: number[]) => A[i].reduce((s, a, k) => s + a * z[k], 0)
  return (h) => {
    const m = [...moyenne]
    estimes.forEach((i, k) => (m[i] += largeur * produit(L, k, h.m)))
    return {
      m,
      pertes: h.pertes.map((r) => par.perteMediane + largeur * (par.pertes[r] - par.perteMediane)),
      aleas: h.aleas.map((z) => largeur * tau * z),
      duel: par.duel.map((d, i) => d + produit(Lduel, i, h.duel)),
      hasard: h.hasard,
      file: h.file.map((z) => sigma_file * z),
    }
  }
}

/** Générateur sfc32 : la même graine redonne les mêmes tirages dans tous les navigateurs. */
export function generateur(graine: number): () => number {
  let [a, b, c, d] = [0x9e3779b9, 0x243f6a88, graine >>> 0, 1]
  const uniforme = () => {
    const t = (((a + b) | 0) + d) | 0
    d = (d + 1) | 0
    a = b ^ (b >>> 9)
    b = (c + (c << 3)) | 0
    c = (((c << 21) | (c >>> 11)) + t) | 0
    return (t >>> 0) / 2 ** 32
  }
  for (let i = 0; i < 15; i++) uniforme()
  return uniforme
}

export function tirer(course: Course, rivaux: number, tirages: number, graine: number): Tirage[] {
  const { par } = course
  const uniforme = generateur(graine)
  const normale = () => Math.sqrt(-2 * Math.log(1 - uniforme())) * Math.cos(2 * Math.PI * uniforme())
  const serie = (n: number, f: () => number) => Array.from({ length: n }, f)
  const echelle = echelonner(par)
  return serie(tirages, () => 0).map(() => echelle({
    m: serie(par.modele.estimes.length, normale),
    pertes: serie(TRAINS_MAX, () => Math.floor(uniforme() * par.pertes.length)),
    aleas: serie(TRAINS_MAX, normale),
    duel: serie(par.duel.length, normale),
    hasard: serie(rivaux, uniforme),
    file: serie(FENETRES_MAX, normale),
  }))
}
