import { readFileSync } from 'node:fs'
import type { ReactElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { beforeEach, describe, expect, it, test } from 'vitest'
import paquet from '../package.json' with { type: 'json' }
import { Fiabilite } from '../src/Fiabilite.tsx'
import { Introuvable } from '../src/Introuvable.tsx'
import { poser } from '../src/langue.ts'
import { fr } from '../src/langues/fr.ts'
import { textes as f } from '../src/langues/fr-fiabilite.tsx'
import { textes as x } from '../src/langues/fr-methode.tsx'
import type { Mesures } from '../src/mesures.ts'
import { Methode, suites } from '../src/Methode.tsx'
import { dossiers, parJour, vus } from '../src/moteur/index.ts'
import { donnees as d, fausser, fichier, mesures as m, texteDe } from './lire.ts'

beforeEach(() => poser(fr))

const nu = (texte: string) => texte.replace(/[\u00a0\u202f\s]+/g, ' ')
/** Le texte affiché, sans l'espace des milliers. */
const sansBalises = (html: string) => nu(html.replace(/<[^>]*>/g, ' ').replace(/(\d)\u202f(?=\d)/g, '$1').replaceAll('&#x27;', "'"))
const rendre = (page: ReactElement) => sansBalises(renderToStaticMarkup(page))
const nombres = (texte: string) => texte.match(/\d+(?:,\d+)?/g) ?? []
const fiabilite = (mesures: Mesures) => rendre(<Fiabilite m={mesures} f={f} />)
const methode = (mesures: Mesures, reseaux = fichier.reseaux) => rendre(<Methode m={mesures} fichier={{ ...fichier, reseaux }} x={x} />)

describe("aucun chiffre mesuré n'est écrit dans les textes : si le fichier change, chacun change", () => {
  const comparer = (vrai: string, faux: string, fixes: RegExp) => {
    const [a, b] = [vrai, faux].map((texte) => nombres(texte.replace(fixes, '')))
    expect(b.length).toBe(a.length)
    expect(a.filter((n, i) => n === b[i])).toEqual([])
    return a.length
  }
  it('Fiabilité', () => {
    expect(comparer(fiabilite(m), fiabilite(fausser(m)), /\bC[1-4]\b/g)).toBeGreaterThan(65)
  })
  it('Méthode, sauf les dates, les 96 heures, les licences et une adresse postale', () => {
    const fixes = /96 heures|\b1er au (10|4) septembre( 2022)?|près le 10 septembre|CDLA-Sharing-1\.0|OFL 1\.1|440 N|#4133|CA 91723/g
    expect(comparer(methode(m), methode(fausser(m), fichier.reseaux.slice(40)), fixes)).toBeGreaterThan(20)
  })
  it('en toutes lettres aussi', () => {
    const { C3 } = m.conditions
    expect(fiabilite(m)).toContain('Quatre conditions écrites avant le test, quatre remplies.')
    const rate = fiabilite({ ...m, conditions: { ...m.conditions, C3: { ...C3, remplie: false } } })
    expect(rate).toContain('Quatre conditions écrites avant le test, trois remplies.')
    expect(rate).toContain('C3, non remplie')
    expect(fiabilite({ ...m, banque: { ...m.banque, fois: 7 } })).toContain('en sept fois plus grand')
  })
})

test('les dessins de Fiabilité sont cachés au lecteur d’écran, et tout ce qu’ils montrent est écrit', () => {
  const html = renderToStaticMarkup(<Fiabilite m={m} f={f} />)
  expect(html.replace(/<div aria-hidden="true">.*?<\/div>|<div class="plan" aria-hidden="true">.*?<\/div><\/div>/g, '')).not.toContain('<i class')
  const lignes = [...html.matchAll(/<li>.*?<\/li>/g)].map(([li]) => nombres(sansBalises(li)).map((n) => Number(n.replace(',', '.'))))
  const { C1, C2, C3, C4 } = m.conditions
  for (const [i, c] of [[0, C1], [1, C2], [3, C4]] as const) expect(lignes[i]).toEqual(expect.arrayContaining([c.mesure, c.de, c.a, c.seuil]))
  expect(lignes[2]).toEqual(expect.arrayContaining([C3.min, C3.max, ...C3.mesures]))
  m.schemas.forEach((s, i) => expect(lignes[4 + i]).toEqual(expect.arrayContaining([s.ecart, s.de, s.a, s.vues, s.passage].map(Math.abs))))
})

test('deux gains, deux pertes, quatre écarts non démontrés, avec les noms de l’écran Régler', () => {
  const texte = fiabilite(m)
  expect(texte).toContain('Il gagne sur deux schémas de blanchiment et perd sur deux autres. Pour les quatre derniers')
  expect(texte.match(/, non démontré/g)?.length).toBe(4)
  for (const { schema } of m.schemas) expect(texte).toContain(`${fr.fiche.forme(schema, 1)} ${schema}`)
})

test("la conclusion est celle de l'étude, mot pour mot", () => {
  expect(nu(texteDe('../docs/sous-le-seuil/README.md'))).toContain(`**${nu(f.etude.conclusion(m.etude))}**`)
})

test('le total vient avant les schémas, avec sa réserve', () => {
  expect(m.completes.de < 0 && m.completes.a > 0).toBe(true)
  expect(fiabilite(m)).toContain("Au total, mon réglage voit 972 réseaux sur 1866, au lieu de 917 : +2,9 points, entre +1,3 et +4,6. Mais sur les seules tentatives complètes, dont tous les paiements tombent dans les dix jours étudiés, l'écart n'est pas démontré : +0,6 point, entre −1,4 et +2,4.")
})

test('les réseaux finis et les autres, au réglage retenu', () => {
  expect(suites(fichier)).toEqual({ passent: 87, passentEtContinuent: 48, finis: 111, finisVus: 72, autres: 84, autresVus: 36 })
  expect(methode(m)).toContain('Le réglage voit 72 des 111 réseaux finis (65 %), et 36 des 84 autres (43 %).')
  expect(methode(m)).toContain('le réglage en a laissé passer 88 %')
})

test('les 52 % et 54 % du pied de page viennent du test et du protocole', () => {
  expect(nombres(nu(fr.cadre.test))).toEqual([m.conditions.C1.mesure, m.prevu].map((n) => String(Math.round(n))))
})

test('rien ne manque dans les textes', () => {
  for (const texte of [fiabilite(m), methode(m), rendre(<Introuvable />)]) expect(texte).not.toMatch(/undefined|null|NaN|\[object/)
  expect(nu(`${fr.fiche.suite} ${fr.fiche.grosAvant} ${fr.fiche.morceaux}`)).toMatch(/ne se touchent pas : le simulateur/)
  expect(fr.fiche.morceaux).toContain('\u00a0:')
})

test.each([['index.html', 'fr', '/', '/partage.png'], ['en.html', 'en', '/en', '/partage-en.png']])(
  "%s : sa langue, une image de partage à la bonne taille, et une adresse écrite à un seul endroit", (fichierHtml, langue, page, image) => {
  const html = texteDe(fichierHtml)
  expect(html).toContain(`<html lang="${langue}">`)
  const lire = (nom: string) => new RegExp(`property="${nom}" content="([^"]+)"`).exec(html)![1]
  const png = readFileSync(new URL(`../public${image}`, import.meta.url))
  expect([png.readUInt32BE(16), png.readUInt32BE(20)].map(String)).toEqual([lire('og:image:width'), lire('og:image:height')])
  expect([lire('og:url'), lire('og:image')]).toEqual([`%SITE%${page}`, `%SITE%${image}`])
  expect(html).not.toContain(new URL(paquet.homepage).host)
  // Les deux fichiers annoncent les mêmes choses.
  const annonces = (f: string) => [...texteDe(f).matchAll(/(?:name|property)="([^"]+)"/g)].map((x) => x[1])
  expect(annonces('en.html')).toEqual(annonces('index.html'))
  // Les chiffres de l'image sont ceux du réglage retenu.
  expect(nombres(lire('og:image:alt')).map(Number)).toEqual([parJour(d, dossiers(d, d.retenu)), d.reseaux.length - vus(d, d.retenu), d.reseaux.length])
})
