import { type ReactNode, useEffect, useState } from 'react'
import { t } from './langue.ts'
import type { Course, Gomme, Pilote, Plan } from './moteur/index.ts'
import { TRAINS_MAX, ajouter, bornes, changerGomme, deplacer } from './plan.ts'
import type { Neutre } from './piste.ts'
import { FORMES } from './textes.ts'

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
  const mots = t.reglages
  return (
    <div className="reglages">
      <table>
        <caption className="invisible">{mots.titre}</caption>
        <thead>
          <tr><th scope="col">{mots.colonnes.relais}</th><th scope="col">{mots.colonnes.pneus}</th><th scope="col" className="chiffre">{mots.colonnes.duree}</th><th scope="col">{mots.colonnes.arret}</th></tr>
        </thead>
        <tbody>
          {plan.map(([debut, gomme, age], i) => {
            const fin = (plan[i + 1]?.[0] ?? pilote.fin + 1) - 1
            const arret = i + 1 < plan.length
            const [min, max] = arret ? bornes(plan, i + 1, pilote.fin) : [0, 0]
            const n = i + 1
            const sous = mots.sous[pilote.etat[fin] as Neutre] as string | undefined
            return (
              <tr key={i}>
                <th scope="row" data-avant={`${mots.colonnes.relais} `}>{n}</th>
                <td>
                  <select value={gomme!} aria-label={mots.pneusDuRelais(n)} onChange={(e) => onPlan(changerGomme(plan, i, e.target.value as Gomme, pilote.plan))}>
                    {course.par.modele.gommes.map((g) => <option key={g} value={g}>{FORMES[g]} {t.gommes[g]}</option>)}
                  </select>
                  {age > 0 && <small className="age">{mots.deja(t.nTours(age))}</small>}
                </td>
                <td className="chiffre">{t.nTours(fin - debut + 1)}</td>
                <td>
                  {arret ? (
                    <div className="arret">
                      <button type="button" disabled={fin <= min} aria-label={mots.arretPlusTot(n)} title={mots.unTourPlusTot}
                        onClick={() => onPlan(deplacer(plan, i + 1, fin - 1, pilote.fin))}>{mots.plusTot}</button>
                      <span className="tour-choisi">{t.relais.tour(fin)}</span>
                      <button type="button" disabled={fin >= max} aria-label={mots.arretPlusTard(n)} title={mots.unTourPlusTard}
                        onClick={() => onPlan(deplacer(plan, i + 1, fin + 1, pilote.fin))}>{mots.plusTard}</button>
                      <button type="button" className="discret" aria-label={mots.supprimerArret(n)} onClick={() => onRetirer(i + 1)}>{mots.supprimer}</button>
                      {sous && <small>{sous}</small>}
                    </div>
                  ) : <span className="arrivee">{mots.arrivee}</span>}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
      <div className="actions">
        <button type="button" id="ajouter" disabled={plan.length >= TRAINS_MAX} onClick={() => onPlan(ajouter(course, pilote, plan))}>{mots.ajouter}</button>
        <button type="button" disabled={!modifie} onClick={onReinitialiser}>{mots.reinitialiser}</button>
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
      setEtat(await copier(location.origin + adresse) ? t.reglages.copie : t.reglages.refusee)
      bouton.focus()
    }}><span aria-live="polite">{etat || t.reglages.copier}</span></button>
  )
}
