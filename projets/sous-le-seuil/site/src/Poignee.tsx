import { type PointerEvent, type RefObject, useRef } from 'react'
import { t } from './langue.ts'
import { DESACTIVE } from './moteur/index.ts'
import { type Cotes, cranLePlusProche } from './scene.ts'

interface Props {
  curseur: RefObject<HTMLInputElement | null>
  cotes: Cotes
  bornes: number[]
  cran: number
  nom: string
  valeur: string
  onRegler: (cran: number) => void
  onTenir: (tenu: boolean) => void
}

/** L'étiquette blanche : on la tire, on clique ses flèches, ou on utilise celles du clavier. */
export function Poignee({ curseur, cotes, bornes, cran, nom, valeur, onRegler, onTenir }: Props) {
  /** Écart entre le doigt et la ligne au moment de la prise, dans l'écran : la scène, elle, ne bouge pas pendant le geste. */
  const prise = useRef<number | null>(null)
  const prendre = (e: PointerEvent) => {
    if (e.button) return
    e.currentTarget.setPointerCapture(e.pointerId)
    prise.current = e.clientY - bornes[cran]
    onTenir(true)
  }
  const tirer = (e: PointerEvent) => {
    if (prise.current === null) return
    const vise = cranLePlusProche(bornes, e.clientY - prise.current)
    if (vise !== cran) onRegler(vise)
  }
  const lacher = () => {
    prise.current = null
    onTenir(false)
  }
  return (
    <div className="poignee" style={{ left: cotes.xPoignee, width: cotes.poignee }}>
      <button type="button" aria-label={t.baisser} aria-disabled={cran === 0} onClick={() => onRegler(cran - 1)}>
        <svg aria-hidden="true" width="18" height="18" viewBox="0 0 18 18"><path d="M9 2v13M3 9.5l6 6 6-6" /></svg>
      </button>
      <div className="curseur">
        <input
          ref={curseur} type="range" min="0" max={DESACTIVE} step="1" value={cran} aria-label={nom} aria-valuetext={valeur}
          onChange={(e) => onRegler(Number(e.target.value))}
        />
        <div className="etiquette" onPointerDown={prendre} onPointerMove={tirer} onPointerUp={lacher} onPointerCancel={lacher}>{valeur}</div>
      </div>
      <button type="button" aria-label={t.monter} aria-disabled={cran === DESACTIVE} onClick={() => onRegler(cran + 1)}>
        <svg aria-hidden="true" width="18" height="18" viewBox="0 0 18 18"><path d="M9 16V3M3 8.5l6-6 6 6" /></svg>
      </button>
    </div>
  )
}
