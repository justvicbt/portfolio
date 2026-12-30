import { expect, test } from 'vitest'
import { fr } from '../src/langues/fr.ts'
import { DESACTIVE, dossiers, parJour, seul } from '../src/moteur/index.ts'
import { avec, donnees as d, fichier } from './lire.ts'

const nu = (texte: string) => texte.replace(/[\u00a0\u202f]/g, ' ')

test('les scénarios sont écrits dans le même ordre que dans le fichier', () => {
  expect(fr.scenarios).toEqual(fichier.scenarios.map((s) => s.nom))
})
test('chaque schéma a sa phrase', () => {
  for (const s of fichier.schemas) expect(fr.fiche.forme(s, 1)).toMatch(/^[A-Z].*\.$/)
  expect(nu(fr.fiche.forme('BIPARTITE', 2))).toBe('2 tentatives mêlées, surtout : un groupe de comptes en paie un autre.')
})
test('le titre donne toujours les deux côtés', () => {
  expect(fr.titre(924, 87, 195).map(nu)).toEqual(['Vous ouvrez 924 dossiers par jour,', 'et 87 réseaux sur 195 passent quand même.'])
  expect(fr.titre(20_000, 2, 195).map(nu)[0]).toBe('Vous ouvrez 20 000 dossiers par jour,')
  expect(fr.titre(0, 195, 195).map(nu)[0]).toBe('Vous ouvrez 0 dossier par jour,')
})
test('la part utile', () => {
  expect(nu(fr.utilite(511, 5_546))).toMatch(/^9 dossiers sur 100 mènent à du blanchiment : /)
  expect(nu(fr.utilite(76, 23_164))).toMatch(/^Moins d'un dossier sur 100 /)
  expect(fr.utilite(0, 0)).toBe('Tous les scénarios sont désactivés.')
})
test('ce que le scénario affiché ouvre à lui seul', () => {
  const [, , , cran] = avec(null, 16, 8, 5_000)
  expect(nu(fr.explication(3, parJour(d, dossiers(d, seul(3, cran)))))).toMatch(/À lui seul, il ouvre 483 dossiers par jour\.$/)
  expect(dossiers(d, seul(0, DESACTIVE))).toBe(0)
  expect(fr.explication(0, null)).toMatch(/Il est désactivé\.$/)
})
test('les seuils et la fiche', () => {
  expect([fr.seuil(0, 5e8), fr.seuil(1, 16), fr.seuil(2, 8), fr.seuil(3, 5_000), fr.seuil(0, null)].map(nu)).toEqual(['500 M$', '16 comptes payés', '8 payeurs', '5 000 $', 'Désactivé'])
  expect(nu(fr.fiche.chiffres(13, 12, 150_000))).toBe('13 comptes, 12 paiements, 150 000 $ en tout.')
  expect(nu(fr.fiche.chiffres(2, 1, 8_400_000))).toBe('2 comptes, 1 paiement, 8,4 M$ en tout.')
  expect([[3], [1, 3], [1, 2, 3]].map(fr.fiche.signale)).toEqual([
    'Signalé par Compte de passage.', 'Signalé par Dispersion et Compte de passage.', 'Signalé par Dispersion, Collecte et Compte de passage.'])
  expect(nu(fr.fiche.conseil(1, 12, 116))).toBe('Le moins cher pour le voir : Dispersion à 12 comptes payés. Cela ouvre 116 dossiers de plus par jour.')
})
