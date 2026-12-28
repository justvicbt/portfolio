import type { PointerEvent } from 'react'
import type { FichierCourse, Resultat } from './moteur/index.ts'
import { heures } from './piste.ts'
import { Axe, Reperes } from './Relais.tsx'
import { famille, rang, secondes } from './textes.ts'

interface Props {
  fichier: FichierCourse
  code: string
  rival: string
  r: Resultat | null
  tour: number
  onRival: (code: string) => void
  onTour: (tour: number) => void
}

function graduations(min: number, max: number): number[] {
  const brut = (max - min) / 4
  const puissance = 10 ** Math.floor(Math.log10(brut))
  const pas = [1, 2, 5, 10].map((k) => k * puissance).find((p) => p >= brut)!
  return Array.from({ length: Math.floor(max / pas) - Math.ceil(min / pas) + 1 }, (_, i) => (Math.ceil(min / pas) + i) * pas)
}

/** Écart avec un rival à la fin de chaque tour : au-dessus de zéro, le pilote est devant. */
export function Ecart({ fichier, code, rival, r, tour, onRival, onTour }: Props) {
  const { tours } = fichier.course
  const fiche = (c: string) => fichier.pilotes.find((p) => p.code === c)!
  const nom = (c: string) => famille(fiche(c).nom, c)
  const adversaire = heures(fiche(rival))
  const devant = (T: Float64Array) => Array.from(T, (t, n) => (n ? adversaire[n] - t : NaN))
  const reel = devant(heures(fiche(code)))
  const [vous, haut, bas] = r ? [devant(r.milieu), devant(r.bande.bas), devant(r.bande.haut)] : [[], [], []]
  const valeurs = [...reel, ...vous, ...haut, ...bas].filter(Number.isFinite)
  const [min, max] = [Math.min(...valeurs, -0.5), Math.max(...valeurs, 0.5)]
  const y = (s: number) => 4 + ((max - s) / (max - min)) * 92
  const ligne = (v: number[]) => v.map((s, n) => (Number.isFinite(s) ? `${Number.isFinite(v[n - 1]) ? 'L' : 'M'}${n} ${y(s).toFixed(2)}` : '')).join('')
  const connus = haut.map((_, n) => n).filter((n) => Number.isFinite(haut[n]) && Number.isFinite(bas[n]))
  const zone = connus.length ? `M${connus.map((n) => `${n} ${y(haut[n]).toFixed(2)}`).join('L')}L${[...connus].reverse().map((n) => `${n} ${y(bas[n]).toFixed(2)}`).join('L')}Z` : ''
  const dire = (s: number | undefined) =>
    s === undefined || !Number.isFinite(s) ? 'pas de temps à ce tour' : Math.abs(s) < 0.05 ? 'à égalité' : `${secondes(Math.abs(s))} ${s > 0 ? 'devant' : 'derrière'}`
  const viser = (e: PointerEvent<HTMLDivElement>) => {
    const { left, width } = e.currentTarget.getBoundingClientRect()
    onTour(Math.min(Math.max(Math.round(((e.clientX - left) / width) * tours), 0), reel.length - 1))
  }
  return (
    <section className="ecart" aria-labelledby="t-ecart">
      <div className="titre">
        <h2 id="t-ecart">Écart avec</h2>
        <select aria-label="Rival" value={rival} onChange={(e) => onRival(e.target.value)}>
          {fichier.pilotes.filter((p) => p.code !== code && p.passages.length).map((p) => (
            <option key={p.code} value={p.code}>{nom(p.code)}{p.place ? `, ${rang(p.place)}` : ''}</option>
          ))}
        </select>
        <p className="lu">
          <span className="fin-de-tour">{tour ? `Fin du tour ${tour}` : 'Départ'}</span>
          {tour > 0 && <span><i className="trait" />Réel : {dire(reel[tour])}</span>}
          {tour > 0 && r && <span><i className="trait vous" />Vous : {dire(vous[tour])}</span>}
        </p>
      </div>
      <div className="axe-commun">
        <Reperes etat={fiche(code).etat_piste} tours={tours} />
        <div className="graduations" aria-hidden="true">
          {graduations(min, max).map((s) => <span key={s} style={{ top: `${y(s)}%` }}>{s > 0 ? '+' : s < 0 ? '−' : ''}{Math.abs(s)}{s === 0 ? ' s' : ''}</span>)}
        </div>
        <div className="plot" onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId)
          viser(e)
        }} onPointerMove={(e) => {
          if (e.buttons) viser(e)
        }}>
          <svg viewBox={`0 0 ${tours} 100`} preserveAspectRatio="none" role="img"
            aria-label={`Écart entre ${nom(code)} et ${nom(rival)}, tour par tour. À la fin du tour ${tour}, vraie course : ${dire(reel[tour])}.`}>
            {graduations(min, max).map((s) => <path key={s} className={s === 0 ? 'zero' : 'grille'} d={`M0 ${y(s)}H${tours}`} />)}
            {r && <path className="bande-80" d={zone} />}
            <path className="courbe" d={ligne(reel)} />
            {r && <path className="courbe vous" d={ligne(vous)} />}
          </svg>
          {y(0) > 18 && <span className="sens haut">{nom(code)} devant</span>}
          {y(0) < 82 && <span className="sens bas">{nom(code)} derrière</span>}
        </div>
        <Axe tours={tours} />
      </div>
      {r && <p className="legende">Trait épais : la simulation du milieu, aussi montrée sur le circuit. Zone grise : 80 % des simulations.</p>}
    </section>
  )
}
