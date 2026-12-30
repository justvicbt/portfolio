import { readFileSync, readdirSync } from 'node:fs'
import type { ReactElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { describe, expect, it, test } from 'vitest'
import { DOCS, type Langue } from '../src/adresse.ts'
import { Fiabilite } from '../src/Fiabilite.tsx'
import { Introuvable } from '../src/Introuvable.tsx'
import { poser } from '../src/langue.ts'
import { textes as fiabiliteEn } from '../src/langues/en-fiabilite.tsx'
import { textes as methodeEn } from '../src/langues/en-methode.tsx'
import { en } from '../src/langues/en.ts'
import { textes as fiabiliteFr } from '../src/langues/fr-fiabilite.tsx'
import { textes as methodeFr } from '../src/langues/fr-methode.tsx'
import { fr } from '../src/langues/fr.ts'
import { Methode } from '../src/Methode.tsx'
import { conseil } from '../src/moteur/index.ts'
import { donnees as d, fausser, fichier, mesures } from './lire.ts'

const LANGUES = { fr: { t: fr, f: fiabiliteFr, x: methodeFr }, en: { t: en, f: fiabiliteEn, x: methodeEn } }
const MOTS: Record<Langue, string[]> = {
  fr: ['deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix', 'onze', 'douze', 'treize', 'quatorze', 'quinze'],
  en: ['two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen'],
}

const rendre = (langue: Langue, page: (l: (typeof LANGUES)[Langue]) => ReactElement) => {
  poser(LANGUES[langue].t)
  return renderToStaticMarkup(page(LANGUES[langue])).replaceAll('&#x27;', "'")
}
const PAGES = {
  Fiabilité: (m: typeof mesures) => ({ f }: (typeof LANGUES)[Langue]) => <Fiabilite m={m} f={f} />,
  Méthode: (m: typeof mesures) => ({ x }: (typeof LANGUES)[Langue]) => <Methode m={m} fichier={fichier} x={x} />,
  'Page introuvable': () => () => <Introuvable />,
}
const sansBalises = (html: string) => html.replace(/<[^>]*>/g, ' ')

/** Tous les nombres d'un texte, en chiffres ou en lettres, dans l'ordre croissant : l'ordre des mots change d'une langue à l'autre.
 *  « Un » et « une » sont surtout des articles : ils ne comptent pas. */
function nombres(langue: Langue, texte: string): number[] {
  const nu = texte.replace(/CDLA-Sharing-1\.0|OFL 1\.1/g, '').replace(/Les deux sortent/, 'Ils sortent')      // « Both come »
  const chiffres = langue === 'fr' ? nu.replace(/(\d)\u202f(?=\d)/g, '$1').replace(/(\d),(?=\d)/g, '$1.') : nu.replace(/(\d),(?=\d{3})/g, '$1')
  const enLettres = MOTS[langue].flatMap((mot, i) => (nu.match(new RegExp(`\\b${mot}\\b`, 'gi')) ?? []).map(() => i + 2))
  return [...(chiffres.match(/\d+(?:\.\d+)?/g) ?? []).map(Number), ...enLettres].sort((a, b) => a - b)
}

/** L'arbre des textes : ses clés, et la nature de chaque feuille. */
function forme(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(forme)
  if (v && typeof v === 'object' && !('$$typeof' in v)) return Object.fromEntries(Object.entries(v).map(([cle, x]) => [cle, forme(x)]))
  return typeof v === 'function' ? `fonction de ${v.length}` : typeof v
}

test.each(['t', 'f', 'x'] as const)('les deux langues ont les mêmes textes : %s', (lot) => {
  expect(forme(LANGUES.en[lot])).toEqual(forme(LANGUES.fr[lot]))
})

describe.each(Object.entries(PAGES))('%s', (_, page) => {
  it('a les mêmes chiffres dans les deux langues, même si le fichier change', () => {
    for (const m of [mesures, fausser(mesures)]) {
      const [a, b] = (['fr', 'en'] as const).map((l) => nombres(l, sansBalises(rendre(l, page(m)))))
      expect(b).toEqual(a)
    }
  })
  it('a la même construction : rien ne manque, ni un paragraphe, ni un lien', () => {
    const [a, b] = (['fr', 'en'] as const).map((l) => rendre(l, page(mesures)).replace(/<\/?i(?: lang="en")?>/g, '').replace(/(?<=>)[^<]+|(?<=^)[^<]+/g, '').replace(/href="\/[^"]*"/g, ''))
    expect(b).toEqual(a)
  })
  it("ne laisse pas de français dans l'anglais", () => {
    const texte = sansBalises(rendre('en', page(mesures)))
    expect(texte.replace('Sous le seuil', '')).not.toMatch(/[éèêàçùîôœ«»]|\b(?:le|la|les|des|une|sur|dans|seuil|dossiers?|réseaux?)\b|\d,\d(?!\d\d)|undefined|null|NaN|\[object/)
  })
})

test('les réserves restent entières en anglais', () => {
  const texte = sansBalises(rendre('en', PAGES.Fiabilité(mesures))).replace(/[\s\u00a0]+/g, ' ')
  expect(texte.match(/not demonstrated/g)?.length).toBe(4 + 2)
  for (const reserve of [
    'But it is the same simulated bank, four times the size.', 'I did not calculate a margin of error', 'it carries no verdict', 'or in a real bank',
    'There is no guarantee these settings would hold in a bank whose customers behave differently.',
    'But on complete laundering attempts alone, those whose payments all fall within the ten days studied, the difference is not demonstrated: +0.6 points, between −1.4 and +2.4.',
  ]) expect(texte).toContain(reserve)
  for (const { t } of Object.values(LANGUES)) expect(t.cadre.simulee).toMatch(/simul/i)
})

test('en anglais, chaque lien vers docs/ prévient que la page est en français', () => {
  const html = rendre('en', PAGES.Fiabilité(mesures)) + rendre('en', PAGES.Méthode(mesures))
  const liens = [...html.matchAll(/<(li|p)>((?:(?!<\/\1>).)*?)<\/\1>/g)].map((x) => x[2]).filter((x) => x.includes(DOCS))
  expect(liens.length).toBe(7)
  for (const lien of liens) expect(lien).toMatch(/\(in French\)$/)
})

describe("l'écran Régler", () => {
  const nu = (texte: string) => texte.replace(/\u00a0/g, ' ')
  it('dit les mêmes chiffres dans les deux langues, pour chaque réseau et chaque cran', () => {
    const dire = (langue: Langue) => {
      const { t } = LANGUES[langue]
      const { fiche: f } = t
      const reseaux = d.reseaux.flatMap((r) => {
        const c = conseil(d, d.retenu, r)
        return [f.forme(r.schema, r.tentatives), f.chiffres(r.comptes, r.paiements, r.montant), t.reseau(true, r.comptes), ...(c ? [f.conseil(c.scenario, d.crans[c.scenario][c.cran], c.dossiers)] : [])]
      })
      const crans = d.crans.flatMap((l, s) => l.flatMap((v, i) => [t.seuil(s, v), t.cran(s, v), t.ligne(t.seuil(s, v), 17 * i, i), t.explication(s, 983 * i)]))
      const restes = [
        ...[[924, 87, 195], [20_000, 1, 195], [1, 0, 195]].flatMap(([a, b, c]) => t.titre(a, b, c)), t.utilite(511, 5_546), t.utilite(76, 23_164), t.utilite(1, 100), t.utilite(0, 0),
        t.plusBas({ reseaux: 6, dossiers: 491 }), t.plusBas({ reseaux: 0, dossiers: 1 }), t.plusBas(null), t.jamais(61), t.jamais(1), t.ligneJamais(61), f.suite, f.grosAvant, t.cadre.test,
      ]
      return [...reseaux, ...crans, ...restes].map((texte) => [texte, nombres(langue, texte)] as const)
    }
    const [a, b] = [dire('fr'), dire('en')]
    expect(b.length).toBe(a.length)
    b.forEach(([texte, n], i) => expect(n, `${a[i][0]} / ${texte}`).toEqual(a[i][1]))
  })
  it('écrit les nombres et les pluriels à l’anglaise', () => {
    expect(en.titre(924, 87, 195).map(nu)).toEqual(['You open 924 cases a day,', 'and 87 of 195 networks still get through.'])
    expect(en.titre(20_000, 1, 195).map(nu)).toEqual(['You open 20,000 cases a day,', 'and 1 of 195 networks still gets through.'])
    expect(en.titre(1, 0, 195).map(nu)).toEqual(['You open 1 case a day,', 'and 0 of 195 networks still get through.'])
    expect([[0, 5e8], [0, 2.5e8], [1, 16], [2, 8], [3, 5_000], [0, null]].map(([s, v]) => nu(en.seuil(s!, v)))).toEqual(['$500M', '$250M', '16 recipients', '8 payers', '$5,000', 'Off'])
    expect(nu(en.fiche.chiffres(2, 1, 8_400_000))).toBe('2 accounts, 1 payment, $8.4M in total.')
    expect([[3], [1, 3], [1, 2, 3]].map(en.fiche.signale)).toEqual([
      'Flagged by Pass-through account.', 'Flagged by Dispersal and Pass-through account.', 'Flagged by Dispersal, Collection and Pass-through account.'])
    expect(nu(en.fiche.conseil(1, 12, 116))).toBe('The cheapest way to detect it: Dispersal at 12 recipients. That opens 116 more cases a day.')
    expect(nu(en.fiche.conseil(1, 12, 1))).toMatch(/That opens 1 more case a day\.$/)
    expect(en.explication(0, null)).toMatch(/It is off\.$/)
  })
})

test("aucun texte n'est écrit dans le CSS ni dans les composants", () => {
  const src = new URL('../src/', import.meta.url)
  for (const f of readdirSync(src)) {
    if (f.endsWith('.css')) expect(readFileSync(new URL(f, src), 'utf8')).not.toMatch(/content: '[^']+'/)
    if (!f.endsWith('.tsx')) continue
    const jsx = readFileSync(new URL(f, src), 'utf8').replace(/\/\*[\s\S]*?\*\/|\/\/.*/g, '')
    expect([...jsx.matchAll(/>([^<>{}=;()]*[a-zé]{3,}[^<>{}=;()]*)<\//g)].map((x) => x[1]), f).toEqual([])
  }
})
