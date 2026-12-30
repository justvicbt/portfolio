import { describe, expect, it } from 'vitest'
import { type Etat, LANGUES, PAGES, ecrireAdresse, langueDe, lireAdresse, pageDe } from '../src/adresse.ts'
import { avec, donnees as d, reglages } from './lire.ts'

const lire = (chemin: string) => lireAdresse(new URL(chemin, 'http://x'), d)
const depart: Etat = { reglage: d.retenu, scenario: 3 }

describe('pages', () => {
  it('chaque page a son adresse, avec ou sans barre à la fin', () => {
    expect(['/', '/fiabilite', '/methode', '/fiabilite/'].map(pageDe)).toEqual(['regler', 'fiabilite', 'methode', 'fiabilite'])
    expect(['/en', '/en/', '/en/reliability', '/en/method/'].map(pageDe)).toEqual(['regler', 'regler', 'fiabilite', 'methode'])
    for (const l of LANGUES) expect(Object.values(PAGES).map((p) => pageDe(p[l]))).toEqual(Object.keys(PAGES))
  })
  it("l'adresse choisit la langue, et rien d'autre", () => {
    for (const a of ['/en', '/en/', '/en/reliability', '/en/nimporte']) expect(langueDe(a), a).toBe('en')
    for (const a of ['/', '/methode', '/english', '/nimporte']) expect(langueDe(a), a).toBe('fr')
  })
  it.each(['/nimporte', '/Fiabilite', '/fiabilite/x', '/donnees', '/index.html', '/en/fiabilite', '/reliability', '/en/en', '/en/nimporte'])("%s n'existe pas", (a) => expect(pageDe(a)).toBeNull())
})

describe('adresse', () => {
  it("reste nue au réglage retenu, et l'ouvre", () => {
    expect(LANGUES.map((l) => ecrireAdresse(depart, d, l))).toEqual(['/', '/en'])
    for (const a of ['/', '/en']) expect(lire(a)).toEqual(depart)
  })
  it('garde le réglage et le scénario affiché, avec les vrais seuils', () => {
    const etat: Etat = { reglage: avec(50_000, null, null, 5_000), scenario: 0 }
    const reglage = 'montant=50000&dispersion=non&collecte=non&passage=5000&voir=montant'
    expect(LANGUES.map((l) => ecrireAdresse(etat, d, l))).toEqual([`/?${reglage}`, `/en?${reglage}`])
  })
  it.each(LANGUES)('se relit à l’identique pour chaque réglage : %s', (langue) => {
    for (const [i, reglage] of reglages.entries()) {
      const etat: Etat = { reglage, scenario: i % 4 }
      const lu = lire(ecrireAdresse(etat, d, langue))
      if (JSON.stringify(lu) !== JSON.stringify(etat)) throw new Error(ecrireAdresse(etat, d, langue))
    }
  })
  it('un seuil absent garde sa valeur retenue', () => {
    expect(lire('/?passage=2000')).toEqual({ reglage: avec(null, 16, 8, 2_000), scenario: 3 })
  })
  it.each([
    '/?passage=4999', '/?passage=', '/?passage=5e3', '/?montant=-1', '/?collecte=8&voir=rien', '/?voir=', '/?passage=<script>',
  ])('une adresse invalide ramène au réglage retenu : %s', (a) => expect(lire(a)).toEqual(depart))
})
