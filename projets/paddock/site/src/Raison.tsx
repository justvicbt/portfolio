import { t } from './langue.ts'
import { majuscule } from './textes.ts'

/** Une raison écrite par le Python ou par le moteur. Si la langue n'a pas de mots pour elle, elle s'affiche en français et le dit. */
export function Raison({ texte, phrase = false }: { texte: string; phrase?: boolean }) {
  const dite = t.raison(texte)
  const lue = dite ?? texte
  return <span lang={dite === null ? 'fr' : undefined}>{phrase ? majuscule(lue) : lue}</span>
}
