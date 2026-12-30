import { describe, expect, it } from 'vitest'
import { type Etat, PAGES, ecrireAdresse, lireAdresse, pageDe } from '../src/adresse.ts'
import { avec, donnees as d, reglages } from './lire.ts'

const lire = (chemin: string) => lireAdresse(new URL(chemin, 'http://x'), d)
const depart: Etat = { reglage: d.retenu, scenario: 3 }

describe('pages', () => {
  it('chaque page a son adresse, avec ou sans barre à la fin', () => {
    expect(['/', '/fiabilite', '/methode', '/fiabilite/'].map(pageDe)).toEqual(['regler', 'fiabilite', 'methode', 'fiabilite'])
    expect(Object.values(PAGES).map(pageDe)).toEqual(Object.keys(PAGES))
  })
  it.each(['/nimporte', '/Fiabilite', '/fiabilite/x', '/donnees', '/index.html'])("%s n'existe pas", (a) => expect(pageDe(a)).toBeNull())
})

describe('adresse', () => {
  it("reste nue au réglage retenu, et l'ouvre", () => {
    expect(ecrireAdresse(depart, d)).toBe('/')
    expect(lire('/')).toEqual(depart)
  })
  it('garde le réglage et le scénario affiché, avec les vrais seuils', () => {
    const etat: Etat = { reglage: avec(50_000, null, null, 5_000), scenario: 0 }
    expect(ecrireAdresse(etat, d)).toBe('/?montant=50000&dispersion=non&collecte=non&passage=5000&voir=montant')
  })
  it('se relit à l’identique pour chaque réglage', () => {
    for (const [i, reglage] of reglages.entries()) {
      const etat: Etat = { reglage, scenario: i % 4 }
      const lu = lire(ecrireAdresse(etat, d))
      if (JSON.stringify(lu) !== JSON.stringify(etat)) throw new Error(ecrireAdresse(etat, d))
    }
  })
  it('un seuil absent garde sa valeur retenue', () => {
    expect(lire('/?passage=2000')).toEqual({ reglage: avec(null, 16, 8, 2_000), scenario: 3 })
  })
  it.each([
    '/?passage=4999', '/?passage=', '/?passage=5e3', '/?montant=-1', '/?collecte=8&voir=rien', '/?voir=', '/?passage=<script>',
  ])('une adresse invalide ramène au réglage retenu : %s', (a) => expect(lire(a)).toEqual(depart))
})
