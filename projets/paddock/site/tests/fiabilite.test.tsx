import { readFileSync } from 'node:fs'
import { renderToStaticMarkup } from 'react-dom/server'
import { beforeEach, describe, expect, test } from 'vitest'
import { Dossier } from '../src/Fiabilite.tsx'
import { poser } from '../src/langue.ts'
import { en } from '../src/langues/en.tsx'
import { textes as textesEn } from '../src/langues/en-fiabilite.tsx'
import { fr } from '../src/langues/fr.tsx'
import { textes as textesFr } from '../src/langues/fr-fiabilite.tsx'
import type { Fiabilite } from '../src/mesures.ts'

const mesures: Fiabilite = JSON.parse(readFileSync(new URL('../public/fiabilite.json', import.meta.url), 'utf8'))
/** Toutes les parties remplies, quel que soit l'avancement de la saison. */
const complet: Fiabilite = { ...mesures, confirmation: { ...mesures.confirmation, cas: 120, courses: 7, cumul: mesures.validation.conditions['1'].map(({ resultat: _, ...c }) => c), verdict: [] } }
const rendre = (f: Fiabilite, d = textesFr) => renderToStaticMarkup(<Dossier f={f} d={d} />).replace(/<[^>]*>/g, ' ').replaceAll('&#x27;', "'")
const nombres = (texte: string) => texte.replace(/(\d)[.,](\d)/g, '$1,$2').match(/\d+(?:,\d+)?/g) ?? []
beforeEach(() => poser(fr))

/** Le même fichier où chaque nombre a changé, y compris dans les textes. */
function fausser(x: unknown): unknown {
  if (typeof x === 'number') return Number.isInteger(x) ? 2 * x + 3 : x * 1.7 + 0.13
  if (typeof x === 'string') return x.includes(' ') ? x.replace(/\d+/g, (n) => String(2 * Number(n) + 3)) : x       // pas les clés : C1, repere2
  if (Array.isArray(x)) return x.map(fausser)
  return x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, fausser(v)])) : x
}

describe.each([['fr', fr, textesFr], ['en', en, textesEn]] as const)('%s', (_, langue, textes) => {
  beforeEach(() => poser(langue))
  test('tous les chiffres viennent de fiabilite.json : si le fichier change, chacun change', () => {
  const [vrais, faux] = [nombres(rendre(complet, textes)), nombres(rendre(fausser(complet) as Fiabilite, textes))]
  expect(vrais.length).toBeGreaterThan(100)
  expect(faux.length).toBe(vrais.length)
  expect(vrais.filter((n, i) => n === faux[i])).toEqual([])
  })
})

test("l'anglais donne exactement les chiffres du français, ni plus ni moins", () => {
  const enFrancais = nombres(rendre(complet)).sort()
  poser(en)
  expect(nombres(rendre(complet, textesEn)).sort()).toEqual(enFrancais)
})

test('la confirmation compte sans juger, puis donne le verdict', () => {
  const { conditions } = mesures.validation
  const { cumul } = complet.confirmation
  const texte = (suite: Partial<Fiabilite['confirmation']>) =>
    rendre({ ...mesures, confirmation: { ...mesures.confirmation, cas: 0, courses: 0, cumul: [], verdict: [], ...suite } }).replace(/\s+/g, ' ').split('Le même test sur une nouvelle saison').at(-1)!
  expect(texte({})).toContain('Aucune course de 2027 pour l\'instant.')
  expect(texte({ cas: 31, courses: 2 })).toMatch(/31 arrêts sur 400, dans 2 courses\. Pas encore de verdict\..*à partir de 5 courses/)
  const enCours = texte({ cas: 120, courses: 7, cumul })
  expect(enCours).toContain('Chiffres cumulés, sans verdict')
  expect(enCours).not.toMatch(/emplie|Le verdict Condition/)
  expect(texte({ cas: 410, courses: 22, cumul, verdict: conditions['1'] })).toMatch(/Le verdict Condition.*Non remplie/)
})

test('le dossier dit ce qui était demandé', () => {
  const texte = rendre(mesures).replace(/\s+/g, ' ')
  for (const attendu of ['Je visais 80 %, j\'ai mesuré 77 %', 'elle a échoué', 'il en fallait 630', 'Spa 2023', 'VSC', 'Les dix pires cas', 'voitures de 2026', '333 arrêts de 2026', '71 % des cas', 'de 65 à 77 %', "C'est 79 % quand rien ne neutralise", 'et 53 % dans le cas contraire', "ce n'est pas une validation", "La place à l'arrivée", 'rivaux']) {
    expect(texte).toContain(attendu)
  }
  expect(texte).not.toMatch(/NaN|undefined|null/)
})
