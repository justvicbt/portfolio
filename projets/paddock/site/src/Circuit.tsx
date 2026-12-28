import { useEffect, useMemo, useRef, useState } from 'react'
import type { FichierCourse } from './moteur/index.ts'
import { mediane } from './moteur/nombres.ts'
import { type Voiture, heures, lireTrace, passages, situer, voiture } from './piste.ts'
import { ETATS, famille } from './textes.ts'

const [LARGEUR, HAUTEUR, MARGE] = [440, 270, 26]
const VITESSES = [1, 10, 30]
const MOUVEMENT_REDUIT = '(prefers-reduced-motion: reduce)'

interface Props {
  fichier: FichierCourse
  code: string
  rival: string | null
  /** Heures du double et tours d'arrêt choisis ; null avec le vrai plan. */
  double: { T: Float64Array; arrets: Set<number> } | null
  tour: number
  premier: number
  onTour: (tour: number) => void
}

/**
 * La course vue du circuit. Le temps se compte en tours du pilote : u = 18,5 est le milieu de son 19e tour. Un tour sous
 * drapeau rouge, qui dure parfois une demi-heure, défile donc comme les autres.
 */
export function Circuit({ fichier, code, rival, double, tour, premier, onTour }: Props) {
  const [vitesse, setVitesse] = useState(10)
  const [lecture, setLecture] = useState(false)
  const [auxStands, setAuxStands] = useState({ reel: false, double: false })
  const u = useRef(tour)
  const points = useRef(new Map<string, SVGGElement>())
  const trace = useMemo(() => lireTrace(fichier.trace, LARGEUR, HAUTEUR, MARGE), [fichier])
  const voitures = useMemo(() => new Map(fichier.pilotes.map((p) => [p.code, voiture(heures(p), passages(p), p.etat_piste)])), [fichier])
  const etat = fichier.pilotes.find((p) => p.code === code)!.etat_piste
  const reelle = voitures.get(code)!
  const fin = reelle.T.length - 1
  const copie = useMemo((): Voiture | null => double && voiture(double.T, double.arrets, etat), [double, etat])

  const dessiner = () => {
    const n = Math.min(Math.floor(u.current), fin - 1)
    const t = reelle.T[n] + (u.current - n) * (reelle.T[n + 1] - reelle.T[n])
    const poser = (cle: string, v: Voiture | null) => {
      const point = points.current.get(cle)
      const place = v && situer(v, t)
      if (point) {
        point.style.visibility = place && !place.auxStands ? 'visible' : 'hidden'
        if (place) point.setAttribute('transform', `translate(${trace.point(place.fraction).map((x) => x.toFixed(1)).join(' ')})`)
      }
      return place?.auxStands ?? false
    }
    for (const [cle, v] of voitures) if (cle !== code) poser(cle, v)
    const stands = { reel: poser(code, reelle), double: poser('double', copie) }
    setAuxStands((avant) => (avant.reel === stands.reel && avant.double === stands.double ? avant : stands))
    document.documentElement.style.setProperty('--u', String(u.current))
  }

  useEffect(() => {
    if (Math.floor(u.current) !== tour) u.current = tour
    dessiner()
  })

  useEffect(() => {
    if (!lecture) return
    const pas = mediane(reelle.T.map((t, n) => t - (reelle.T[n - 1] ?? NaN)))
    if (matchMedia(MOUVEMENT_REDUIT).matches) {          // un tour à la fois, sans glisser
      const id = setInterval(() => avancer(Math.floor(u.current) + 1), Math.max((pas / vitesse) * 1000, 700))
      return () => clearInterval(id)
    }
    let avant = performance.now()
    let id = requestAnimationFrame(function image(t) {
      avancer(u.current + (Math.min(t - avant, 100) / 1000) * (vitesse / pas))
      avant = t
      id = requestAnimationFrame(image)
    })
    return () => cancelAnimationFrame(id)

    function avancer(vers: number) {
      const n = Math.floor(u.current)
      u.current = Math.min(vers, fin)
      dessiner()
      if (Math.floor(u.current) !== n) onTour(Math.floor(u.current))
      if (u.current >= fin) setLecture(false)
    }
  })

  const enregistrer = (cle: string) => (g: SVGGElement | null) => {
    if (g) points.current.set(cle, g)
    else points.current.delete(cle)
  }
  const fiche = (c: string) => fichier.pilotes.find((p) => p.code === c)!
  const autres = fichier.pilotes.filter((p) => p.code !== code).sort((a, b) => Number(a.code === rival) - Number(b.code === rival))
  const nom = famille(fiche(code).nom, code)
  const affiche = Math.min(Math.max(Math.ceil(u.current), 1), fin)
  const neutre = ETATS[etat[affiche - 1]]
  return (
    <section className="circuit" aria-labelledby="t-circuit">
      <h2 id="t-circuit">Sur le circuit</h2>
      <svg viewBox={`0 0 ${LARGEUR} ${HAUTEUR}`} role="img" aria-label={`Tracé du circuit et position des voitures au tour ${affiche}`}>
        <path className="piste" d={trace.chemin} />
        <circle className="ligne-depart" r="3" transform={`translate(${trace.point(0).join(' ')})`} />
        {autres.map((p) => (
          <g key={p.code} ref={enregistrer(p.code)} className={p.code === rival ? 'voiture rival' : 'voiture'}>
            <circle r={p.code === rival ? 5.5 : 4} fill={`#${p.couleur}`} />
            {p.code === rival && <text y="-9">{famille(p.nom, p.code)}</text>}
          </g>
        ))}
        <g ref={enregistrer(code)} className="voiture reel"><circle r="7" fill={`#${fiche(code).couleur}`} /><text y="-11">{nom}</text></g>
        {double && <g ref={enregistrer('double')} className="voiture double"><circle r="8" style={{ stroke: `#${fiche(code).couleur}` }} /><text y="20">vous</text></g>}
      </svg>
      <p className="legende-circuit">
        <span><i className="rond plein" style={{ background: `#${fiche(code).couleur}` }} />{nom}, vraie course{auxStands.reel && <b> : aux stands</b>}</span>
        {double && <span><i className="rond creux" style={{ borderColor: `#${fiche(code).couleur}` }} />{nom}, votre plan{auxStands.double && <b> : aux stands</b>}</span>}
        {neutre && <span className={`etat-${etat[affiche - 1]}`}>{neutre.nom}</span>}
      </p>
      <div className="lecture">
        <button type="button" className="lire" onClick={() => {
          if (u.current >= fin) u.current = premier
          setLecture(!lecture)
        }}>{lecture ? 'Pause' : 'Lecture'}</button>
        <label className="tours">
          <span>Tour {affiche} sur {fin}</span>
          <input type="range" min={premier} max={fin} value={tour} aria-label="Tour affiché" aria-valuetext={`tour ${affiche}`}
            onChange={(e) => {
              setLecture(false)
              u.current = Number(e.target.value)
              onTour(Number(e.target.value))
            }} />
        </label>
        <fieldset className="vitesses">
          <legend className="invisible">Vitesse de lecture</legend>
          {VITESSES.map((v) => (
            <label key={v}><input type="radio" name="vitesse" checked={vitesse === v} onChange={() => setVitesse(v)} /><span>×{v}</span></label>
          ))}
        </fieldset>
      </div>
    </section>
  )
}
