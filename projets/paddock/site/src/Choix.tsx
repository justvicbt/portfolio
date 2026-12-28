import { useRef } from 'react'
import type { Index } from './donnees.ts'
import type { FichierCourse } from './moteur/index.ts'
import { enClair, famille, majuscule, rang } from './textes.ts'

export function ChoixCourse({ index, valeur, onChange }: { index: Index | null; valeur: string; onChange: (course: string) => void }) {
  const saisons = [...new Set(index?.courses.map((c) => c.saison))].reverse()
  const choisie = index?.courses.find((c) => c.fichier === valeur)
  return (
    <label className="choix course">
      <span className="invisible">Course</span>
      {/* La liste est posée par-dessus, transparente : fermée, elle montrerait aussi « (à consulter seulement) ». */}
      <span className="affiche" aria-hidden="true">{choisie ? `${choisie.nom} ${choisie.saison}` : ' '}</span>
      <select value={valeur} onChange={(e) => onChange(e.target.value)}>
        {!index && <option value={valeur}>{valeur}</option>}
        {saisons.map((s) => (
          <optgroup key={s} label={`Saison ${s}`}>
            {index!.courses.filter((c) => c.saison === s).map((c) => (
              <option key={c.fichier} value={c.fichier}>{c.nom} {s}{c.modifiables ? '' : ' (à consulter seulement)'}</option>
            ))}
          </optgroup>
        ))}
      </select>
    </label>
  )
}

/** Pourquoi personne n'est modifiable dans cette course. */
export const courseFermee = (f: FichierCourse) => `course non rejouable, car ${enClair(f.confiance.raison!)}`

/** Tous les pilotes, dans l'ordre d'arrivée. Ceux qui ne sont pas modifiables restent consultables, grisés, avec la raison. */
export function ChoixPilote({ fichier, code, onChange }: { fichier: FichierCourse; code: string; onChange: (code: string) => void }) {
  const liste = useRef<HTMLDivElement>(null)
  const bouton = useRef<HTMLButtonElement>(null)
  const choisi = fichier.pilotes.find((p) => p.code === code)!
  const course = fichier.modele ? null : courseFermee(fichier)
  return (
    <div className="choix pilote">
      <button ref={bouton} type="button" className="liste" popoverTarget="pilotes">
        <i className="pastille" style={{ background: `#${choisi.couleur}` }} /><span className="invisible">Pilote : </span>{famille(choisi.nom, code)}<small>{choisi.ecurie}</small>
      </button>
      <div id="pilotes" popover="auto" ref={liste} onToggle={(e) => {
        if (e.newState === 'open') liste.current!.querySelector<HTMLElement>('[aria-current]')?.focus()
      }} onBeforeToggle={() => {
        const { left, bottom } = bouton.current!.getBoundingClientRect()
        liste.current!.style.setProperty('--x', `${left + window.scrollX}px`)
        liste.current!.style.setProperty('--y', `${bottom + window.scrollY + 4}px`)
      }}>
        <p>On ne modifie qu'un pilote à la fois. Si vous en choisissez un autre, vous repartez de la vraie course.</p>
        <ol>
          {fichier.pilotes.map((p) => {
            const raison = p.modifiable ? null : (p.raison ?? course)
            return (
              <li key={p.code}>
                <button type="button" className={raison ? 'non-modifiable' : ''} aria-current={p.code === code || undefined}
                  onClick={() => {
                    liste.current!.hidePopover()
                    onChange(p.code)
                  }}>
                  <span className="rang">{p.place ? rang(p.place) : '–'}</span>
                  <i className="pastille" style={{ background: `#${p.couleur}` }} />
                  <span>{famille(p.nom, p.code)}</span>
                  <small>{p.ecurie}</small>
                  {raison && <small className="raison">{majuscule(enClair(raison))}</small>}
                </button>
              </li>
            )
          })}
        </ol>
      </div>
    </div>
  )
}
