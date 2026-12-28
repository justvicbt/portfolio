import { type ReactNode, useEffect, useState } from 'react'
import type { Course, Gomme, Pilote, Plan } from './moteur/index.ts'
import { TRAINS_MAX, ajouter, bornes, changerGomme, deplacer } from './plan.ts'
import { GOMMES, pluriel } from './textes.ts'

const SOUS: Record<string, string> = { S: 'sous safety car', V: 'sous VSC', R: 'sous drapeau rouge' }

interface Props {
  course: Course
  pilote: Pilote
  plan: Plan
  modifie: boolean
  onPlan: (plan: Plan) => void
  onRetirer: (i: number) => void
  onReinitialiser: () => void
  children: ReactNode
}

/** Le même plan que la bande, relais par relais, avec des boutons et des listes. */
export function Reglages({ course, pilote, plan, modifie, onPlan, onRetirer, onReinitialiser, children }: Props) {
  return (
    <div className="reglages">
      <table>
        <caption className="invisible">Vos relais</caption>
        <thead>
          <tr><th scope="col">Relais</th><th scope="col">Pneus</th><th scope="col" className="chiffre">Durée</th><th scope="col">Arrêt</th></tr>
        </thead>
        <tbody>
          {plan.map(([debut, gomme, age], i) => {
            const fin = (plan[i + 1]?.[0] ?? pilote.fin + 1) - 1
            const arret = i + 1 < plan.length
            const [min, max] = arret ? bornes(plan, i + 1, pilote.fin) : [0, 0]
            const n = i + 1
            return (
              <tr key={i}>
                <th scope="row">{n}</th>
                <td>
                  <select value={gomme!} aria-label={`Pneus du relais ${n}`} onChange={(e) => onPlan(changerGomme(plan, i, e.target.value as Gomme, pilote.plan))}>
                    {course.par.modele.gommes.map((g) => <option key={g} value={g}>{GOMMES[g].forme} {GOMMES[g].nom}</option>)}
                  </select>
                  {age > 0 && <small className="age">déjà {pluriel(age, 'tour')}</small>}
                </td>
                <td className="chiffre">{pluriel(fin - debut + 1, 'tour')}</td>
                <td>
                  {arret ? (
                    <div className="arret">
                      <button type="button" disabled={fin <= min} aria-label={`Arrêt ${n} : un tour plus tôt`} title="Un tour plus tôt"
                        onClick={() => onPlan(deplacer(plan, i + 1, fin - 1, pilote.fin))}>Plus tôt</button>
                      <span className="tour-choisi">tour {fin}</span>
                      <button type="button" disabled={fin >= max} aria-label={`Arrêt ${n} : un tour plus tard`} title="Un tour plus tard"
                        onClick={() => onPlan(deplacer(plan, i + 1, fin + 1, pilote.fin))}>Plus tard</button>
                      <button type="button" className="discret" aria-label={`Supprimer l'arrêt ${n}`} onClick={() => onRetirer(i + 1)}>Supprimer</button>
                      {SOUS[pilote.etat[fin]] && <small>{SOUS[pilote.etat[fin]]}</small>}
                    </div>
                  ) : <span className="arrivee">arrivée</span>}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
      <div className="actions">
        <button type="button" id="ajouter" disabled={plan.length >= TRAINS_MAX} onClick={() => onPlan(ajouter(course, pilote, plan))}>Ajouter un arrêt</button>
        <button type="button" disabled={!modifie} onClick={onReinitialiser}>Réinitialiser</button>
        {children}
      </div>
    </div>
  )
}

/** Hors https, comme sur un téléphone en wifi, le navigateur n'a pas de presse-papiers : on copie alors une zone de texte. */
async function copier(texte: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(texte)
    return true
  } catch {
    const zone = document.createElement('textarea')
    zone.value = texte
    zone.style.position = 'fixed'
    document.body.append(zone)
    zone.select()
    const fait = document.execCommand('copy')
    zone.remove()
    return fait
  }
}

export function CopierLien({ adresse }: { adresse: string }) {
  const [etat, setEtat] = useState('')
  useEffect(() => {
    if (!etat) return
    const id = setTimeout(() => setEtat(''), 2500)
    return () => clearTimeout(id)
  }, [etat])
  return (
    <button type="button" className="copier" onClick={async (e) => {
      const bouton = e.currentTarget
      setEtat(await copier(location.origin + adresse) ? 'Lien copié' : 'Copie refusée')
      bouton.focus()
    }}><span aria-live="polite">{etat || 'Copier le lien'}</span></button>
  )
}
