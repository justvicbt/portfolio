/** Les fonctions de numpy dont le moteur Python se sert, avec les mêmes conventions. */

/** Médiane des valeurs finies ; NaN s'il n'y en a pas. */
export function mediane(valeurs: Iterable<number>): number {
  return centile(valeurs, 50)
}

/** Centile avec interpolation linéaire, sur les valeurs finies. */
export function centile(valeurs: Iterable<number>, p: number): number {
  const v = Float64Array.from(valeurs).filter(Number.isFinite).sort()
  if (!v.length) return NaN
  const rang = ((v.length - 1) * p) / 100
  const bas = Math.floor(rang)
  const haut = Math.min(bas + 1, v.length - 1)
  if (p === 50) return (v[bas] + v[Math.ceil(rang)]) / 2
  return v[bas] + (v[haut] - v[bas]) * (rang - bas)
}

export function borner(x: number, min: number, max: number): number {
  return Math.min(Math.max(x, min), max)
}

/** Arrondi à la microseconde, la moitié vers le pair comme numpy. */
export function arrondir(x: number): number {
  const y = x * 1e6
  const bas = Math.floor(y)
  const reste = y - bas
  return (reste > 0.5 || (reste === 0.5 && bas % 2 !== 0) ? bas + 1 : bas) / 1e6
}

/** Nombre de valeurs triées strictement inférieures à x. */
export function rangDe(triees: ArrayLike<number>, x: number): number {
  let bas = 0
  let haut = triees.length
  while (bas < haut) {
    const milieu = (bas + haut) >> 1
    if (triees[milieu] < x) bas = milieu + 1
    else haut = milieu
  }
  return bas
}

/** Triangle inférieur L tel que L × Lᵀ = matrice. */
export function cholesky(matrice: number[][]): number[][] {
  const L = matrice.map((ligne) => ligne.map(() => 0))
  for (let i = 0; i < matrice.length; i++) {
    for (let j = 0; j <= i; j++) {
      let s = matrice[i][j]
      for (let k = 0; k < j; k++) s -= L[i][k] * L[j][k]
      L[i][j] = i === j ? Math.sqrt(s) : s / L[j][j]
    }
  }
  return L
}
