import { readFileSync } from 'node:fs'
import { renderToStaticMarkup } from 'react-dom/server'
import { expect, test } from 'vitest'
import { Dossier } from '../src/Fiabilite.tsx'
import type { Fiabilite } from '../src/mesures.ts'

const mesures: Fiabilite = JSON.parse(readFileSync(new URL('../public/fiabilite.json', import.meta.url), 'utf8'))
const rendre = (f: Fiabilite) => renderToStaticMarkup(<Dossier f={f} />).replace(/<[^>]*>/g, ' ').replaceAll('&#x27;', "'")
const nombres = (texte: string) => texte.match(/\d+(?:,\d+)?/g) ?? []

/** Le même fichier où chaque nombre a changé, y compris dans les textes. */
function fausser(x: unknown): unknown {
  if (typeof x === 'number') return Number.isInteger(x) ? 2 * x + 3 : x * 1.7 + 0.13
  if (typeof x === 'string') return x.includes(' ') ? x.replace(/\d+/g, (n) => String(2 * Number(n) + 3)) : x       // pas les clés : C1, repere2
  if (Array.isArray(x)) return x.map(fausser)
  return x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, fausser(v)])) : x
}

test('tous les chiffres viennent de fiabilite.json : si le fichier change, chacun change', () => {
  const [vrais, faux] = [nombres(rendre(mesures)), nombres(rendre(fausser(mesures) as Fiabilite))]
  expect(vrais.length).toBeGreaterThan(100)
  expect(faux.length).toBe(vrais.length)
  expect(vrais.filter((n, i) => n === faux[i])).toEqual([])
})

test('le dossier dit ce qui était demandé', () => {
  const texte = rendre(mesures).replace(/\s+/g, ' ')
  for (const attendu of ['80 % visés, 77 % mesurés', 'elle a échoué', 'il en fallait 630', 'Spa 2023', 'VSC', 'Les dix pires cas', 'voitures de 2026', "La place à l'arrivée", 'rivaux']) {
    expect(texte).toContain(attendu)
  }
  expect(texte).not.toMatch(/NaN|undefined|null/)
})
