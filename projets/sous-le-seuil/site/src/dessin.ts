import type { Reseau } from './moteur/index.ts'

const point = ({ points }: Reseau, i: number) => [points[2 * i], points[2 * i + 1]] as const
const couples = ({ liens }: Reseau) => Array.from({ length: liens.length / 2 }, (_, i) => [liens[2 * i], liens[2 * i + 1]] as const)

/** Les tracés d'un réseau, dans un carré de 100 sur 100 : un trait par couple de comptes, un point par compte. */
export function tracer(r: Reseau): { traits: string; points: string } {
  const paires = new Set(couples(r).filter(([de, vers]) => de !== vers).map(([de, vers]) => `${Math.min(de, vers)} ${Math.max(de, vers)}`))
  return {
    traits: [...paires].map((p) => {
      const [a, b] = p.split(' ').map((i) => point(r, Number(i)))
      return `M${a[0]} ${a[1]}L${b[0]} ${b[1]}`
    }).join(''),
    points: Array.from({ length: r.comptes }, (_, i) => `M${point(r, i).join(' ')}h0`).join(''),
  }
}

/** Au-delà, les flèches se confondent avec les points. */
export const COMPTES_FLECHES = 25

/** Où se pose la pointe, du payeur (0) au payé (1). Contre le compte payé, celles d'une collecte se confondraient. */
const POSE = 0.6

/** Une pointe par couple payeur, payé. longueur : dans l'échelle du dessin. */
export function flecher(r: Reseau, longueur: number): string {
  if (r.comptes > COMPTES_FLECHES) return ''
  return couples(r).map(([de, vers]) => {
    if (de === vers) return ''
    const [[x0, y0], [x1, y1]] = [point(r, de), point(r, vers)]
    const distance = Math.hypot(x1 - x0, y1 - y0)
    const long = Math.min(longueur, distance * 0.4)
    const [u, v] = [(x1 - x0) / distance, (y1 - y0) / distance]
    const [px, py] = [x0 + (x1 - x0) * POSE + (u * long) / 2, y0 + (y1 - y0) * POSE + (v * long) / 2]
    const [bx, by] = [px - u * long, py - v * long]
    const demi = long * 0.48
    const f = (n: number) => n.toFixed(1)
    return `M${f(px)} ${f(py)}L${f(bx - v * demi)} ${f(by + u * demi)}L${f(bx + v * demi)} ${f(by - u * demi)}z`
  }).join('')
}
