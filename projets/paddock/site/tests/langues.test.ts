import { readFileSync, readdirSync } from 'node:fs'
import { describe, expect, it, test } from 'vitest'
import { en } from '../src/langues/en.tsx'
import { textes as fiabiliteEn } from '../src/langues/en-fiabilite.tsx'
import { fr } from '../src/langues/fr.tsx'

// Ces tests lisent le code, jamais les fichiers publiés : une raison nouvelle ne doit pas empêcher de publier une course.
const lire = (chemin: string) => readFileSync(new URL(`../../${chemin}`, import.meta.url), 'utf8')
const [course, moteur, exporter, classement] = ['course', 'moteur', 'export', 'classement'].map((f) => lire(`src/paddock/rejeu/${f}.py`))
const typescript = lire('site/src/moteur/course.ts')

/** Le corps d'une fonction Python ou TypeScript, jusqu'à la suivante. */
const corps = (code: string, debut: string) => {
  const i = code.indexOf(debut)
  expect(i, debut).toBeGreaterThan(-1)
  const suite = code.slice(i + 1).search(/\n(?:def|export|class|[A-Z_]+ =) ?/)
  return code.slice(i, suite < 0 ? undefined : i + 1 + suite)
}
const textes = (code: string, motif: RegExp) => [...code.matchAll(motif)].map((m) => m[1])
/** Ce que le code met à la place de chaque accolade. */
const EXEMPLES: [RegExp, string][] = [
  [/\$?\{(?:n_pertes|n)\}/g, '3'], [/\{MIN_ARRETS\}/g, '5'], [/\$?\{vu(?::\.0f)?\}/g, '30'], [/\$?\{c\.trainsMin\}/g, '3'], [/\$\{[^}]*EN_GOMME[^}]*\}|\{gommes?\}/g, 'médium'],
  [/\{en_moins\}/g, '1'], [/\{-?s\}/g, '10'], [/\{motif\}/g, 'safety car infringement'], [/\{nous:\.3f\}/g, '0,003'], [/\{eux:\.3f\}/g, '0,196'], [/\{[ab]\}|\{', '\.join\(devant\)\}/g, 'Piastri'],
]
const remplir = (texte: string) => EXEMPLES.reduce((s, [de, a]) => s.replace(de, a), texte)

const RAISONS = {
  pilotes: [
    ...textes(corps(course, 'STATUTS ='), /: "([^"]+)"/g), ...textes(corps(course, 'def _raison'), /return "([^"]+)"/g),
    ...textes(course, /raisons(?:\[d\] = |\.setdefault\(d, )"([^"]+)"/g), ...textes(exporter, /SANS_USURE = "([^"]+)"/g),
  ],
  courses: [
    ...textes(corps(moteur, 'def confiance'), /return "\w+", f?"([^"]+)"/g), ...textes(corps(exporter, 'EN_CLAIR ='), /"([^"]+)"/g),
    ...textes(corps(exporter, 'def expliquer'), /return f"([^"]+)"/g).filter((r) => !r.includes('{raison}')),
  ],
  refus: [...textes(corps(moteur, 'def refus'), /return f?"([^"]+)"/g), ...textes(corps(typescript, 'export function refus'), /return ["'`](.+)["'`]\n/g)],
  classement: [
    ...textes(classement, /(?:propres|out)\[d\] = f?"([^"]+)"/g), ...textes(classement, /else f"([^"]+)"/g), 'décalé par Piastri', 'décalé par Piastri, Gasly',
    '1 tour de moins au classement officiel, après enquête (safety car infringement)',
  ],
}

describe('les raisons écrites par le Python et le moteur', () => {
  it('sont toutes relues dans le code', () => {
    // Une raison ajoutée au code change ces nombres : il faut alors la traduire, puis les mettre à jour.
    expect(Object.entries(RAISONS).map(([nom, l]) => [nom, l.length])).toEqual([['pilotes', 11], ['courses', 14], ['refus', 10], ['classement', 10]])
  })
  it.each(Object.values(RAISONS).flat().filter((r) => r !== 'décalé par ').map(remplir))('ont une traduction : %s', (raison) => {
    expect(raison).not.toMatch(/[{}]/)
    const dite = en.raison(raison)
    expect(dite).toBeTruthy()
    expect(dite).not.toMatch(/[éèêàçùîô]|\$|undefined|\b(?:le|la|les|des|une|sur|dans|pneus?|arrêts?|tours?|course)\b/)
  })
  it('une raison inconnue reste en français, sans erreur', () => {
    expect(en.raison('une raison encore inconnue')).toBeNull()
    expect(en.raison('18 pilotes : une raison encore inconnue')).toBeNull()
    expect(fr.raison('une raison encore inconnue')).toBe('une raison encore inconnue')
    expect(en.raison('18 pilotes : des tours manquent dans les données')).toBe('18 drivers: laps are missing from the data')
    expect(en.nomCourse('Pays inconnu')).toBe('Pays inconnu')
  })
  it('gardent leurs nombres et leurs noms', () => {
    expect(en.raison("0,003 s entre Russell et Verstappen dans nos heures, 0,196 s à l'officiel")).toBe('0.003 s between Russell and Verstappen in the timing data, 0.196 s in the official classification')
    expect(en.raison('décalé par Piastri, Colapinto, Gasly')).toBe('because Piastri, Colapinto and Gasly were reclassified')
    expect(en.raison("relais trop long, personne n'a dépassé 32 tours en médium ce jour-là")).toBe('this stint is too long, nobody went past 32\u00a0laps on the medium that day')
  })
})

test('chaque course que le Python sait nommer a un nom anglais', () => {
  const noms = textes(corps(exporter, 'NOMS ='), /: "([^"]+)"/g)
  expect(noms.length).toBeGreaterThan(25)
  const memes = noms.filter((n) => en.nomCourse(n) === n)
  expect(memes).toEqual(['Miami', 'Monaco', 'Canada', 'Las Vegas', 'Qatar', 'Portugal'])
})

test('les causes des pires cas, écrites à la main, ont une traduction', () => {
  const [entete, ...lignes] = lire('docs/rejeu/results/v2_validation_pires_causes.csv').trim().split('\n')
  expect(entete).toMatch(/cause$/)
  const causes = lignes.map((l) => /(?:"([^"]+)"|([^,]+))$/.exec(l.trim())!).map((m) => m[1] ?? m[2])
  expect(causes.length).toBe(10)
  for (const c of causes) expect(fiabiliteEn.defauts.cause(c), c).toBeTruthy()
  expect(fiabiliteEn.defauts.cause('une cause nouvelle')).toBeNull()
})

test("aucun texte n'est écrit dans le CSS ni dans les composants", () => {
  const src = new URL('../src/', import.meta.url)
  expect(readFileSync(new URL('style.css', src), 'utf8')).not.toMatch(/content: '[^']*[a-z]{2}/i)
  for (const f of readdirSync(src).filter((f) => f.endsWith('.tsx'))) {
    const jsx = readFileSync(new URL(f, src), 'utf8').replace(/\/\*[\s\S]*?\*\/|\/\/.*|<p lang="en">[\s\S]*?<\/p>/g, '')
    expect([...jsx.matchAll(/>([^<>{}=;()]*[a-zé]{3,}[^<>{}=;()]*)<\//g)].map((m) => m[1]), f).toEqual(f === 'Cadre.tsx' ? ['Paddock'] : [])
  }
})
