import { type CSSProperties, type RefObject, useEffect, useRef, useState } from 'react'
import { t } from './langue.ts'
import { mediane } from './moteur/nombres.ts'
import { Axe } from './Relais.tsx'

const VITESSES = [1, 10, 30]
export const MOUVEMENT_REDUIT = '(prefers-reduced-motion: reduce)'

export interface Horloge {
  /** Instant affiché, en tours du pilote : 18,5 est le milieu de son 19e tour. */
  u: RefObject<number>
  premier: number
  fin: number
  lecture: boolean
  vitesse: number
  setVitesse: (v: number) => void
  basculer: () => void
  aller: (tour: number) => void
  /** Ce que la scène redessine à chaque image ; ms : temps écoulé depuis la précédente, null hors lecture. */
  peintre: RefObject<((ms: number | null) => void) | null>
}

/** Le tour en cours à l'instant u, de 1 à fin. */
export const tourAffiche = (u: number, fin: number) => Math.min(Math.max(Math.ceil(u), 1), fin)

/**
 * Le temps se compte en tours du pilote. Un tour sous drapeau rouge, qui dure parfois une demi-heure, défile donc comme les
 * autres. À chaque image, aucun état React ne change : seulement des attributs.
 */
export function useLecture(T: Float64Array, premier: number, tour: number, onTour: (tour: number) => void): Horloge {
  const [vitesse, setVitesse] = useState(10)
  const [lecture, setLecture] = useState(false)
  const u = useRef(tour)
  const peintre: Horloge['peintre'] = useRef(null)
  const fin = T.length - 1

  const peindre = (ms: number | null) => {
    peintre.current?.(ms)
    for (const el of document.getElementsByClassName('suit')) (el as HTMLElement).style.setProperty('--u', String(u.current))
    const bulle = document.getElementById('bulle')
    const texte = t.relais.tour(tourAffiche(u.current, fin))
    if (bulle && bulle.textContent !== texte) bulle.textContent = texte
  }

  useEffect(() => {
    if (Math.floor(u.current) !== tour) u.current = tour
    peindre(lecture ? 0 : null)
  })

  useEffect(() => {
    if (!lecture) return
    const pas = mediane(T.map((t, n) => t - (T[n - 1] ?? NaN)))
    if (matchMedia(MOUVEMENT_REDUIT).matches) {          // un tour à la fois, sans glisser
      const id = setInterval(() => avancer(Math.floor(u.current) + 1, null), Math.max((pas / vitesse) * 1000, 700))
      return () => clearInterval(id)
    }
    let avant = performance.now()
    let id = requestAnimationFrame(function image(t) {
      const ms = Math.max(Math.min(t - avant, 100), 0)
      avancer(u.current + (ms / 1000) * (vitesse / pas), ms)
      avant = t
      id = requestAnimationFrame(image)
    })
    return () => cancelAnimationFrame(id)

    function avancer(vers: number, ms: number | null) {
      const n = Math.floor(u.current)
      u.current = Math.min(vers, fin)
      peindre(ms)
      if (Math.floor(u.current) !== n) onTour(Math.floor(u.current))
      if (u.current >= fin) setLecture(false)
    }
  })

  return {
    u, premier, fin, lecture, vitesse, setVitesse, peintre,
    basculer() {
      if (u.current >= fin) u.current = premier
      setLecture(!lecture)
    },
    aller(vers) {
      setLecture(false)
      u.current = vers
      onTour(vers)
    },
  }
}

export function Lecteur({ horloge: { lecture, basculer, vitesse, setVitesse }, vide }: { horloge: Horloge; vide: boolean }) {
  return (
    <div className="lecteur">
      <button type="button" className="lire" disabled={vide} onClick={basculer}>{lecture ? t.lecteur.pause : t.lecteur.lire}</button>
      <fieldset className="vitesses">
        <legend className="invisible">{t.lecteur.vitesse}</legend>
        {VITESSES.map((v) => (
          <label key={v}><input type="radio" name="vitesse" checked={vitesse === v} onChange={() => setVitesse(v)} /><span>×{v}</span></label>
        ))}
      </fieldset>
    </div>
  )
}

/** Le curseur de temps, sur l'axe des bandes. Un pilote qui abandonne ou prend un tour a un curseur plus court que l'axe. */
export function Temps({ horloge: { u, premier, fin, aller }, tour, tours, vide }: { horloge: Horloge; tour: number; tours: number; vide: boolean }) {
  return (
    <div className="temps">
      <Axe tours={tours} />
      <input type="range" disabled={vide} min={premier} max={fin} value={tour} aria-label={t.lecteur.tourAffiche} aria-valuetext={t.relais.tour(tourAffiche(u.current, fin))}
        style={{ '--de': premier, '--a': fin } as CSSProperties} onChange={(e) => aller(Number(e.target.value))} />
      <div className="porte-bulle suit" aria-hidden="true"><span id="bulle" /></div>
    </div>
  )
}
