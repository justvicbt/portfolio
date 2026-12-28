import { type PointerEvent, useEffect, useMemo, useRef, useState } from 'react'
import type { FichierCourse } from './moteur/index.ts'
import { mediane } from './moteur/nombres.ts'
import { LOIN, type Nom, type Voiture, heures, lireTrace, passages, placerNoms, situer, voiture } from './piste.ts'
import { ETATS, famille } from './textes.ts'

const [LARGEUR, HAUTEUR, MARGE] = [440, 270, 26]
const VITESSES = [1, 10, 30]
/** Voitures nommées autour du pilote : à moins de cette part de tour, et pas plus de ce nombre. */
const [PROCHE, PROCHES_MAX] = [0.08, 4]
/** Rayon d'un geste au doigt, et taille des noms, en pixels de l'écran. */
const [GESTE_PX, NOM_PX] = [24, 13.5]
const DOUBLE = 'double'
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
  const dessin = useRef<SVGSVGElement>(null)
  const points = useRef(new Map<string, SVGGElement>())
  const rappels = useRef<SVGPathElement>(null)
  const noms = useRef(new Map<string, SVGTextElement>())
  const cotes = useRef(new Map<string, number>())
  const places = useRef(new Map<string, { x: number; y: number; fraction: number }>())
  const designe = useRef<string | null>(null)
  const [autour, setAutour] = useState('')
  const trace = useMemo(() => lireTrace(fichier.trace, LARGEUR, HAUTEUR, MARGE), [fichier])
  const voitures = useMemo(() => new Map(fichier.pilotes.map((p) => [p.code, voiture(heures(p), passages(p), p.etat_piste)])), [fichier])
  const fiche = (c: string) => fichier.pilotes.find((p) => p.code === c)!
  const etat = fiche(code).etat_piste
  const coequipier = fichier.pilotes.find((p) => p.code !== code && p.ecurie === fiche(code).ecurie)?.code ?? null
  const reelle = voitures.get(code)!
  const fin = reelle.T.length - 1
  const copie = useMemo((): Voiture | null => double && voiture(double.T, double.arrets, etat), [double, etat])

  const rayon = (cle: string) => (cle === code ? 7 : cle === DOUBLE ? 10 : cle === rival || cle === coequipier ? 5.5 : 4)

  /** Trois lettres pour les voitures proches et le rival, le nom entier de celle qu'on désigne, « vous » pour le double. */
  const nommer = () => {
    const ici = places.current
    const echelle = LARGEUR / (dessin.current?.clientWidth || LARGEUR)
    const siens = [code, DOUBLE].flatMap((c) => ici.get(c) ?? [])
    const distance = (f: number) => Math.min(...siens.map((s) => Math.min(Math.abs(s.fraction - f), 1 - Math.abs(s.fraction - f))))
    const proches = [...ici].filter(([c, p]) => c !== code && c !== DOUBLE && c !== rival && distance(p.fraction) < PROCHE)
      .sort((a, b) => distance(a[1].fraction) - distance(b[1].fraction)).slice(0, PROCHES_MAX).map(([c]) => c)
    const ordre = [...new Set([designe.current, code, DOUBLE, rival, ...proches])].filter((c): c is string => c !== null && ici.has(c))
    const texte = (c: string) => (c === DOUBLE ? 'vous' : c === designe.current ? famille(fiche(c).nom, c) : c)
    const demandes = ordre.map((cle): Nom => ({ cle, ...ici.get(cle)!, rayon: rayon(cle), largeur: (texte(cle).length * 0.62 + 0.4) * NOM_PX * echelle }))
    const poses = placerNoms(demandes, { largeur: LARGEUR, hauteur: HAUTEUR, ligne: NOM_PX * 1.15 * echelle }, ici.values(), cotes.current)
    dessin.current?.style.setProperty('font-size', `${NOM_PX * echelle}px`)
    for (const [cle, el] of noms.current) {
      const pose = poses.get(cle)
      el.style.visibility = pose ? 'visible' : 'hidden'
      if (!pose) continue
      cotes.current.set(cle, pose.cote)
      el.textContent = texte(cle)
      el.setAttribute('x', pose.x.toFixed(1))
      el.setAttribute('y', pose.y.toFixed(1))
    }
    rappels.current?.setAttribute('d', demandes.map(({ cle, x, y }) => {
      const pose = poses.get(cle)
      return pose && pose.cote >= LOIN ? `M${x.toFixed(1)} ${y.toFixed(1)}L${pose.x.toFixed(1)} ${pose.y.toFixed(1)}` : ''
    }).join(''))
    setAutour(ordre.filter((c) => c !== code && c !== DOUBLE && poses.get(c)).sort().join(' '))
  }

  /** Le point le plus proche du doigt ou de la souris. */
  const designer = (e: PointerEvent<SVGSVGElement>) => {
    const { left, top, width } = e.currentTarget.getBoundingClientRect()
    const echelle = LARGEUR / width
    const [x, y] = [(e.clientX - left) * echelle, (e.clientY - top) * echelle]
    const [cle, d] = [...places.current].filter(([c]) => c !== DOUBLE).map(([c, p]) => [c, Math.hypot(p.x - x, p.y - y)] as const)
      .reduce((a, b) => (b[1] < a[1] ? b : a), ['', Infinity] as const)
    const vise = d < GESTE_PX * echelle ? cle : null
    if (vise === designe.current) return
    designe.current = vise
    nommer()
  }

  const dessiner = () => {
    const n = Math.min(Math.floor(u.current), fin - 1)
    const t = reelle.T[n] + (u.current - n) * (reelle.T[n + 1] - reelle.T[n])
    const poser = (cle: string, v: Voiture | null) => {
      const point = points.current.get(cle)
      const place = v && situer(v, t)
      if (point) {
        point.style.visibility = place && !place.auxStands ? 'visible' : 'hidden'
        places.current.delete(cle)
        if (place) {
          const [x, y] = trace.point(place.fraction)
          point.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)})`)
          if (!place.auxStands) places.current.set(cle, { x, y, fraction: place.fraction })
        }
      }
      return place?.auxStands ?? false
    }
    for (const [cle, v] of voitures) if (cle !== code) poser(cle, v)
    const stands = { reel: poser(code, reelle), double: poser(DOUBLE, copie) }
    if (!copie) places.current.delete(DOUBLE)
    nommer()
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

  const garder = <E extends Element>(table: Map<string, E>, cle: string) => (el: E | null) => {
    if (el) table.set(cle, el)
    else table.delete(cle)
  }
  const autres = fichier.pilotes.filter((p) => p.code !== code).sort((a, b) => Number(a.code === rival) - Number(b.code === rival))
  const nom = famille(fiche(code).nom, code)
  const affiche = Math.min(Math.max(Math.ceil(u.current), 1), fin)
  const neutre = ETATS[etat[affiche - 1]]
  return (
    <section className="circuit" aria-labelledby="t-circuit">
      <h2 id="t-circuit">Sur le circuit</h2>
      <svg ref={dessin} viewBox={`0 0 ${LARGEUR} ${HAUTEUR}`} role="img" aria-label={`Tracé du circuit et position des voitures au tour ${affiche}`}
        onPointerDown={designer} onPointerMove={(e) => {
          if (e.pointerType === 'mouse') designer(e)
        }} onPointerLeave={(e) => {
          if (e.pointerType !== 'mouse' || !designe.current) return
          designe.current = null
          nommer()
        }}>
        <path className="piste" d={trace.chemin} />
        <circle className="ligne-depart" r="3" transform={`translate(${trace.point(0).join(' ')})`} />
        <path ref={rappels} className="rappel" />
        {autres.map((p) => (
          <g key={p.code} ref={garder(points.current, p.code)} className={`voiture${p.code === coequipier ? ' coequipier' : ''}`}>
            <circle r={rayon(p.code)} fill={`#${p.couleur}`} />
          </g>
        ))}
        <g ref={garder(points.current, code)} className="voiture reel"><circle r="7" fill={`#${fiche(code).couleur}`} /></g>
        {double && <g ref={garder(points.current, DOUBLE)} className="voiture double"><circle r="8" style={{ stroke: `#${fiche(code).couleur}` }} /></g>}
        {[...fichier.pilotes.map((p) => p.code), ...(double ? [DOUBLE] : [])].map((c) => <text key={c} ref={garder(noms.current, c)} />)}
      </svg>
      <p className="legende-circuit">
        <span><i className="rond plein" style={{ background: `#${fiche(code).couleur}` }} />{nom}, vraie course{auxStands.reel && <b> : aux stands</b>}</span>
        {double && <span><i className="rond creux" style={{ borderColor: `#${fiche(code).couleur}` }} />{nom}, votre plan{auxStands.double && <b> : aux stands</b>}</span>}
        {coequipier && <span><i className="rond coequipier" style={{ background: `#${fiche(code).couleur}` }} />{famille(fiche(coequipier).nom, coequipier)}, coéquipier</span>}
        {neutre && <span className={`etat-${etat[affiche - 1]}`}>{neutre.nom}</span>}
      </p>
      <p className="autour">
        {autour ? `Autour : ${autour.split(' ').map((c) => `${c} ${famille(fiche(c).nom, c)}`).join(', ')}. ` : ''}Survolez ou touchez un point pour lire son nom.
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
