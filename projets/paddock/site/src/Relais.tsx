import { type KeyboardEvent, type PointerEvent, type ReactNode, useLayoutEffect, useRef } from 'react'
import { t } from './langue.ts'
import type { FichierPilote, Gomme, Plan } from './moteur/index.ts'
import type { Neutre } from './piste.ts'
import { bornes, espacer } from './plan.ts'
import { FORMES } from './textes.ts'

interface Segment {
  debut: number
  fin: number
  gomme: Gomme | null
}

function segments(trains: [debut: number, gomme: Gomme | null, ...unknown[]][], fin: number): Segment[] {
  const out: Segment[] = []
  trains.forEach(([debut, gomme], i) => {
    const suivant = (trains[i + 1]?.[0] ?? fin + 1) - 1
    // Pneus relevés tour par tour : deux morceaux inconnus qui se suivent n'en font qu'un.
    if (gomme === null && out.at(-1)?.gomme === null) out[out.length - 1].fin = suivant
    else out.push({ debut, fin: suivant, gomme })
  })
  return out
}

/** Périodes neutralisées du pilote : [état, premier tour, dernier tour]. */
export function neutralisations(etat: string): [etat: Neutre, debut: number, fin: number][] {
  return [...etat.matchAll(/S+|V+|R+/g)].map((m) => [m[0][0] as Neutre, m.index + 1, m.index + m[0].length])
}

/** Place d'une suite de tours sur l'axe. */
const etendue = (debut: number, fin: number, tours: number) => ({ left: `${((debut - 1) / tours) * 100}%`, width: `${((fin - debut + 1) / tours) * 100}%` })

/** Écarte les libellés d'une ligne chaque fois que sa largeur change ; milieu : ils se centrent sur leur place. */
function useEspacement(selecteur: string, milieu: boolean, cle: string) {
  const ligne = useRef<HTMLDivElement>(null)
  useLayoutEffect(() => {
    const ranger = () => {
      const [boite, textes] = [ligne.current, [...(ligne.current?.querySelectorAll<HTMLElement>(selecteur) ?? [])]]
      if (!boite) return
      const largeurs = textes.map((t) => t.offsetWidth)
      const places = textes.map((t, i) => (Number(t.dataset.part) * boite.clientWidth) - (milieu ? largeurs[i] / 2 : 0))
      espacer(places, largeurs, boite.clientWidth).forEach((x, i) => (textes[i].style.left = `${x.toFixed(1)}px`))
    }
    const guetteur = new ResizeObserver(ranger)
    guetteur.observe(ligne.current!)
    document.fonts.ready.then(ranger)
    return () => guetteur.disconnect()
  }, [selecteur, milieu, cle])
  return ligne
}

/** Fond commun aux bandes et au graphique : neutralisations et tour affiché, sur le même axe des tours. */
export function Reperes({ etat, tours, noms = false }: { etat: string; tours: number; noms?: boolean }) {
  const zones = neutralisations(etat)
  const ligne = useEspacement('.nom-zone', false, `${etat} ${tours}`)
  return (
    <div className="reperes" aria-hidden="true" ref={ligne}>
      {zones.map(([e, debut, fin]) => <div key={debut} className={`zone zone-${e}`} style={etendue(debut, fin, tours)} />)}
      {noms && zones.map(([e, debut]) => <span key={debut} className={`nom-zone nom-${e}`} data-part={(debut - 1) / tours}>{t.etats[e].court}</span>)}
      <div className="curseur suit" />
    </div>
  )
}

/** Les gommes, puis le voile des neutralisations, puis le texte : il reste lisible sous une safety car. */
function Bande({ lot, etat, tours, classe }: { lot: Segment[]; etat: string; tours: number; classe: string }) {
  return (
    <div className={`bande ${classe}`}>
      {lot.map(({ debut, fin, gomme }) => <div key={debut} className={`segment gomme-${gomme ?? 'inconnue'}`} style={etendue(debut, fin, tours)} />)}
      {neutralisations(etat).map(([e, debut, fin]) => <i key={debut} className={`voile voile-${e}`} style={etendue(debut, fin, tours)} />)}
      {lot.map(({ debut, fin, gomme }, i) => (
        <div key={debut} style={etendue(debut, fin, tours)}
          className={`segment texte-bande gomme-${gomme ?? 'inconnue'}${i ? ' poignee-avant' : ''}${i < lot.length - 1 ? ' poignee-apres' : ''}`}>
          <span className="forme">{gomme ? FORMES[gomme] : '?'}</span>
          <span className="gomme">{gomme ? t.gommes[gomme] : t.relais.inconnus}</span>
          <span className="longueur">{t.nTours(fin - debut + 1)}</span>
        </div>
      ))}
    </div>
  )
}

interface Props {
  fiche: FichierPilote
  tours: number
  vraisArrets: number[]
  /** null : le pilote n'est pas modifiable, il n'y a que la vraie bande. */
  plan: Plan | null
  refuse: boolean
  onDeplacer: (i: number, tour: number) => void
  onRetirer: (i: number) => void
  /** Le curseur de temps, sur le même axe que les bandes. */
  children: ReactNode
}

export function Relais({ fiche, tours, vraisArrets, plan, refuse, onDeplacer, onRetirer, children }: Props) {
  const fin = fiche.passages.length
  const reels = segments(plan ? fiche.plan : fiche.pneus, fin)
  const arretsReels = useEspacement('span', true, `${vraisArrets} ${tours}`)
  return (
    <div className="relais">
      <div className="axe-commun">
        <Reperes etat={fiche.etat_piste} tours={tours} noms />
        <span className="nom-bande">{t.relais.reel}</span>
        <div className="arrets-reels" aria-hidden="true" ref={arretsReels}>
          {vraisArrets.map((n) => <span key={n} data-part={n / tours}>{n}</span>)}
        </div>
        <Bande lot={reels} etat={fiche.etat_piste} tours={tours} classe="reelle" />
        {plan && (
          <>
            <span className="nom-bande vous">{t.relais.vous}</span>
            <div className={`zone-vous${refuse ? ' refuse' : ''}`}>
              <Bande lot={segments(plan, fin)} etat={fiche.etat_piste} tours={tours} classe="choisie" />
              {plan.slice(1).map(([debut], k) => (
                <Poignee key={k} rang={k + 1} tour={debut - 1} tours={tours} limites={bornes(plan, k + 1, fin)}
                  onDeplacer={(t) => onDeplacer(k + 1, t)} onRetirer={() => onRetirer(k + 1)} />
              ))}
            </div>
          </>
        )}
        {children}
      </div>
    </div>
  )
}

export function Axe({ tours }: { tours: number }) {
  const marques = Array.from({ length: Math.floor(tours / 10) }, (_, i) => (i + 1) * 10).filter((n) => n < tours - 3)
  return (
    <div className="axe" aria-hidden="true">
      {[1, ...marques, tours].map((n) => <span key={n} style={{ left: `${((n - 0.5) / tours) * 100}%` }}>{n === 1 ? t.relais.tour(1) : n}</span>)}
    </div>
  )
}

interface PropsPoignee {
  rang: number
  tour: number
  tours: number
  limites: [min: number, max: number]
  onDeplacer: (tour: number) => void
  onRetirer: () => void
}

function Poignee({ rang, tour, tours, limites: [min, max], onDeplacer, onRetirer }: PropsPoignee) {
  const geste = useRef<{ x: number; tour: number } | null>(null)
  const bouger = (e: PointerEvent<HTMLDivElement>) => {
    if (!geste.current) return
    const largeur = e.currentTarget.parentElement!.clientWidth
    const vise = Math.min(Math.max(geste.current.tour + Math.round(((e.clientX - geste.current.x) / largeur) * tours), min), max)
    if (vise !== tour) onDeplacer(vise)
  }
  const touche = (e: KeyboardEvent) => {
    const vises: Record<string, number> = {
      ArrowLeft: tour - 1, ArrowDown: tour - 1, ArrowRight: tour + 1, ArrowUp: tour + 1, PageDown: tour - 5, PageUp: tour + 5, Home: min, End: max,
    }
    if (e.key === 'Delete' || e.key === 'Backspace') onRetirer()
    else if (e.key in vises) onDeplacer(Math.min(Math.max(vises[e.key], min), max))
    else return
    e.preventDefault()
  }
  return (
    <div className="poignee" role="slider" tabIndex={0} aria-label={t.relais.arret(rang)} aria-valuemin={min} aria-valuemax={max} aria-valuenow={tour}
      aria-valuetext={t.relais.tour(tour)} style={{ left: `${(tour / tours) * 100}%` }} onKeyDown={touche}
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId)
        geste.current = { x: e.clientX, tour }
      }}
      onPointerMove={bouger} onPointerUp={() => (geste.current = null)} onPointerCancel={() => (geste.current = null)}>
      <span className="prise" aria-hidden="true"><svg viewBox="0 0 16 10"><path d="M5 1 1 5l4 4M11 1l4 4-4 4" /></svg></span>
      <span className="tour-arret" aria-hidden="true">{tour}</span>
    </div>
  )
}
