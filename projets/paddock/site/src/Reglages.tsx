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
}

/** Le même plan que la bande, relais par relais, avec des boutons et des listes. */
export function Reglages({ course, pilote, plan, modifie, onPlan, onRetirer, onReinitialiser }: Props) {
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
      </div>
    </div>
  )
}
