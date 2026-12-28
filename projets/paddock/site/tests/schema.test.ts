import Ajv2020 from 'ajv/dist/2020.js'
import { expect, test } from 'vitest'
import { fichierCourse, fichiers, schema, toutes } from './lire.ts'

test('chaque fichier de course suit le schéma', () => {
  const valider = new Ajv2020({ strict: false }).compile(schema())
  expect(fichiers.length).toBeGreaterThan(toutes ? 40 : 0)
  for (const f of fichiers) expect(valider(fichierCourse(f.replace('.json', ''))), `${f} ${JSON.stringify(valider.errors)}`).toBe(true)
})
