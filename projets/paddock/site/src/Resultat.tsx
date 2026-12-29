import { Fragment } from 'react'
import { t } from './langue.ts'
import type { Causes, Resultat } from './moteur/index.ts'
import { arrondirEnsemble, issues, pourcent, secondes, signe } from './textes.ts'

const PLACES_MAX = 6
const TOUJOURS: (keyof Causes)[] = ['pneus', 'arrets', 'trafic']

/** Mieux, pareil, moins bien : les mêmes parts que la phrase, sur une seule barre. */
export function Issues({ r, reelle }: { r: Resultat; reelle: number }) {
  const { mieux, pareil, moins } = issues(r, reelle)
  const parts = [
    { classe: 'mieux', ...t.resultat.mieux(reelle), part: mieux },
    { classe: 'pareil', ...t.resultat.pareil(reelle), part: pareil }, { classe: 'moins', ...t.resultat.moins, part: moins },
  ].filter((p) => p.part > 0)
  return (
    <div className="issues">
      <div className="barre-issues" aria-hidden="true">{parts.map((p) => <span key={p.classe} className={p.classe} style={{ flexGrow: p.part }} />)}</div>
      <ul>{parts.map((p) => <li key={p.classe}><i className={p.classe} /><span className="long">{p.long}</span><span className="court">{p.court}</span> <strong>{pourcent(p.part)}</strong></li>)}</ul>
    </div>
  )
}

/** Places les plus fréquentes, dans l'ordre, et le reste réuni. */
function Places({ places, reelle }: { places: Resultat['places']; reelle: number }) {
  const vues = [...places].sort((a, b) => b[1] - a[1]).slice(0, PLACES_MAX).filter(([, part]) => part >= 0.01).sort((a, b) => a[0] - b[0])
  const autres = 1 - vues.reduce((s, [, part]) => s + part, 0)
  const lignes = [...vues.map(([place, part]) => ({ nom: t.rang(place), part, vraie: place === reelle })),
    ...(autres >= 0.005 ? [{ nom: t.resultat.autre, part: autres, vraie: false }] : [])]
  return (
    <section aria-labelledby="t-places">
      <h2 id="t-places">{t.resultat.places}</h2>
      <ul className="places">
        {lignes.map(({ nom, part, vraie }) => (
          <li key={nom}>
            <span className="rang">{nom}</span>
            <span className="barre"><span style={{ width: `${part * 100}%` }} /></span>
            <span className="chiffre">{pourcent(part)}</span>
            <small>{vraie && t.resultat.vraiePlace}</small>
          </li>
        ))}
      </ul>
    </section>
  )
}

/** D'où vient le temps gagné, cause par cause. */
export function Pourquoi({ gain, retard }: { gain: NonNullable<Resultat['gain']>; retard: Resultat['retard'] }) {
  const mots = t.resultat
  const cles = (Object.keys(mots.causes) as (keyof Causes)[]).filter((c) => TOUJOURS.includes(c) || Math.abs(gain.causes[c]) >= 0.05)
  const valeurs = arrondirEnsemble(cles.map((c) => gain.causes[c]))
  const etendue = Math.max(...valeurs.map(Math.abs), Math.abs(gain.bas), Math.abs(gain.haut), 1)
  const x = (s: number) => 50 + (s / etendue) * 50
  const barre = (a: number, b: number) => ({ left: `${x(Math.min(a, b))}%`, width: `${x(Math.max(a, b)) - x(Math.min(a, b))}%` })
  return (
    <section aria-labelledby="t-causes">
      <h2 id="t-causes">{mots.pourquoi}</h2>
      <table className="causes">
        <caption className="invisible">{mots.causesTitre}</caption>
        <tbody>
          {cles.map((c, i) => (
            <Fragment key={c}>
              <tr>
                <th scope="row">{mots.causes[c].nom}</th>
                <td className="echelle" aria-hidden="true"><span className="barre-cause" style={barre(0, valeurs[i])} /></td>
                <td className="chiffre">{signe(valeurs[i])} s</td>
              </tr>
              <tr className="sens-cause"><td colSpan={3}>{mots.causes[c].sens}</td></tr>
            </Fragment>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <th scope="row">{mots.gainMoyen}</th>
            <td className="echelle" aria-hidden="true">
              <span className="intervalle" style={barre(gain.bas, gain.haut)} /><span className="moyenne" style={{ left: `${x(gain.moyenne)}%` }} />
            </td>
            <td className="chiffre">{signe(gain.moyenne)} s</td>
          </tr>
        </tfoot>
      </table>
      <p className="legende">{mots.lireLesBarres(pourcent(0.8))}</p>
      {retard.perdu + retard.gagne > 0 && (
        <p className="note">
          {retard.perdu > 0 && mots.tourPerdu(retard.reel > 0, pourcent(retard.perdu))}
          {retard.gagne > 0 && mots.tourRepris(pourcent(retard.gagne))}
          {mots.pasDeSecondes}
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
        <h2 id="t-gain" className="invisible">{t.resultat.tempsGagne}</h2>
        {gain ? <p className="gain">{t.resultat.gain(signe(gain.moyenne), pourcent(0.8), signe(gain.bas), signe(gain.haut))}</p>
          : <p className="gain">{t.resultat.sansGain}</p>}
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
  const mots = t.resultat
  return (
    <section className="resultat reel" aria-labelledby="t-reel">
      <h2 id="t-reel">{mots.vraieCourse}</h2>
      <dl>
        <div><dt>{mots.place}</dt><dd>{place ? t.rang(place) : mots.nonClasse}</dd></div>
        {place !== null && place > 1 && (retard > 0 || ecart !== null) && (
          <div><dt>{mots.derriere}</dt><dd>{retard > 0 ? mots.toursDeRetard(retard) : secondes(ecart!)}</dd></div>
        )}
        <div><dt>{mots.arrets(arrets.length)}</dt><dd>{mots.auxTours(arrets)}</dd></div>
      </dl>
      {modifiable && <p className="note">{mots.changez}</p>}
    </section>
  )
}
