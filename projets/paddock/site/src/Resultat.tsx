import { Fragment } from 'react'
import type { Causes, Resultat } from './moteur/index.ts'
import { arrondirEnsemble, issues, pourcent, rang, secondes, signe, tours } from './textes.ts'

const PLACES_MAX = 6
const NOMS: Record<keyof Causes, string> = {
  pneus: 'Pneus', arrets: 'Arrêts', rates: 'Arrêt raté', trafic: 'Trafic et duels', neutralisations: 'Neutralisations', penalites: 'Pénalités',
}
const SENS: Record<keyof Causes, string> = {
  pneus: "pneus plus neufs ou plus usés qu'en vrai, tour après tour",
  arrets: "arrêts en plus ou en moins, plus lents ou plus rapides qu'en vrai",
  rates: "temps perdu à l'arrêt raté, retiré ou déplacé",
  trafic: "temps perdu derrière d'autres voitures, ou gagné en roulant seul",
  neutralisations: 'écarts effacés derrière la safety car ou sous drapeau rouge',
  penalites: "secondes payées à un autre arrêt, ou ajoutées à l'arrivée",
}
const TOUJOURS: (keyof Causes)[] = ['pneus', 'arrets', 'trafic']

/** Mieux, pareil, moins bien : les mêmes parts que la phrase, sur une seule barre. */
export function Issues({ r, reelle }: { r: Resultat; reelle: number }) {
  const { mieux, pareil, moins } = issues(r, reelle)
  const parts = [
    { classe: 'mieux', nom: `Mieux que ${rang(reelle)} :`, court: 'Mieux', part: mieux },
    { classe: 'pareil', nom: `${rang(reelle)}, comme en vrai :`, court: 'Pareil', part: pareil }, { classe: 'moins', nom: 'Moins bien :', court: 'Moins bien', part: moins },
  ].filter((p) => p.part > 0)
  return (
    <div className="issues">
      <div className="barre-issues" aria-hidden="true">{parts.map((p) => <span key={p.classe} className={p.classe} style={{ flexGrow: p.part }} />)}</div>
      <ul>{parts.map((p) => <li key={p.classe}><i className={p.classe} /><span className="long">{p.nom}</span><span className="court">{p.court}</span> <strong>{pourcent(p.part)}</strong></li>)}</ul>
    </div>
  )
}

/** Places les plus fréquentes, dans l'ordre, et le reste réuni. */
function Places({ places, reelle }: { places: Resultat['places']; reelle: number }) {
  const vues = [...places].sort((a, b) => b[1] - a[1]).slice(0, PLACES_MAX).filter(([, part]) => part >= 0.01).sort((a, b) => a[0] - b[0])
  const autres = 1 - vues.reduce((s, [, part]) => s + part, 0)
  const lignes = [...vues.map(([place, part]) => ({ nom: rang(place), part, vraie: place === reelle })),
    ...(autres >= 0.005 ? [{ nom: 'autre', part: autres, vraie: false }] : [])]
  return (
    <section aria-labelledby="t-places">
      <h2 id="t-places">Place à l'arrivée</h2>
      <ul className="places">
        {lignes.map(({ nom, part, vraie }) => (
          <li key={nom}>
            <span className="rang">{nom}</span>
            <span className="barre"><span style={{ width: `${part * 100}%` }} /></span>
            <span className="chiffre">{pourcent(part)}</span>
            <small>{vraie && 'vraie place'}</small>
          </li>
        ))}
      </ul>
    </section>
  )
}

/** D'où vient le temps gagné, cause par cause. */
export function Pourquoi({ gain, retard }: { gain: NonNullable<Resultat['gain']>; retard: Resultat['retard'] }) {
  const cles = (Object.keys(NOMS) as (keyof Causes)[]).filter((c) => TOUJOURS.includes(c) || Math.abs(gain.causes[c]) >= 0.05)
  const valeurs = arrondirEnsemble(cles.map((c) => gain.causes[c]))
  const etendue = Math.max(...valeurs.map(Math.abs), Math.abs(gain.bas), Math.abs(gain.haut), 1)
  const x = (s: number) => 50 + (s / etendue) * 50
  const barre = (a: number, b: number) => ({ left: `${x(Math.min(a, b))}%`, width: `${x(Math.max(a, b)) - x(Math.min(a, b))}%` })
  return (
    <section aria-labelledby="t-causes">
      <h2 id="t-causes">D'où vient le temps gagné ou perdu</h2>
      <table className="causes">
        <caption className="invisible">Secondes gagnées ou perdues, en moyenne sur les simulations</caption>
        <tbody>
          {cles.map((c, i) => (
            <Fragment key={c}>
              <tr>
                <th scope="row">{NOMS[c]}</th>
                <td className="echelle" aria-hidden="true"><span className="barre-cause" style={barre(0, valeurs[i])} /></td>
                <td className="chiffre">{signe(valeurs[i])} s</td>
              </tr>
              <tr className="sens-cause"><td colSpan={3}>{SENS[c]}</td></tr>
            </Fragment>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <th scope="row">Gain moyen</th>
            <td className="echelle" aria-hidden="true">
              <span className="intervalle" style={barre(gain.bas, gain.haut)} /><span className="moyenne" style={{ left: `${x(gain.moyenne)}%` }} />
            </td>
            <td className="chiffre">{signe(gain.moyenne)} s</td>
          </tr>
        </tfoot>
      </table>
      <p className="legende">À droite du trait, c'est du temps gagné, à gauche du temps perdu. La ligne grise couvre 80&nbsp;% des simulations.</p>
      {retard.perdu + retard.gagne > 0 && (
        <p className="note">
          {retard.perdu > 0 && `Il perd un tour${retard.reel ? ' de plus' : ''} dans ${pourcent(retard.perdu)} des simulations. `}
          {retard.gagne > 0 && `Il reprend un tour dans ${pourcent(retard.gagne)} des simulations. `}
          Ces simulations comptent pour la place, mais pas pour les secondes.
        </p>
      )}
    </section>
  )
}

export function PanneauResultat({ r: { places, gain }, reelle, enCours }: { r: Resultat; reelle: number; enCours: boolean }) {
  return (
    <div className="resultat" aria-busy={enCours}>
      <Places places={places} reelle={reelle} />
      <section aria-labelledby="t-gain">
        <h2 id="t-gain" className="invisible">Temps gagné à l'arrivée</h2>
        {gain ? <p className="gain">Temps gagné : <strong>{signe(gain.moyenne)}&nbsp;s</strong> en moyenne. Dans 80&nbsp;% des simulations, entre {signe(gain.bas)} et {signe(gain.haut)}&nbsp;s.</p>
          : <p className="gain">Le nombre de tours n'est plus le même que dans la vraie course, donc un écart en secondes n'aurait pas de sens.</p>}
      </section>
    </div>
  )
}

interface PropsReel {
  place: number | null
  retard: number
  /** Secondes derrière le premier, au même nombre de tours. */
  ecart: number | null
  arrets: number[]
  modifiable: boolean
}

export function PanneauReel({ place, retard, ecart, arrets, modifiable }: PropsReel) {
  return (
    <section className="resultat reel" aria-labelledby="t-reel">
      <h2 id="t-reel">La vraie course</h2>
      <dl>
        <div><dt>Place</dt><dd>{place ? rang(place) : 'non classé'}</dd></div>
        {place !== null && place > 1 && (retard > 0 || ecart !== null) && (
          <div><dt>Derrière le premier</dt><dd>{retard > 0 ? tours(retard) : secondes(ecart!)}</dd></div>
        )}
        <div><dt>{arrets.length > 1 ? 'Arrêts' : 'Arrêt'}</dt><dd>{arrets.length ? `tour ${arrets.join(', ')}` : 'aucun'}</dd></div>
      </dl>
      {modifiable && <p className="note">Changez le plan pour voir ici la place à l'arrivée et le temps gagné, et plus bas d'où il vient.</p>}
    </section>
  )
}
