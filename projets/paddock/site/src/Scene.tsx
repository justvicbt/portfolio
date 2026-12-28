import { type PointerEvent, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { type Horloge, MOUVEMENT_REDUIT, tourAffiche } from './lecture.tsx'
import { type Cadre, type Projection, cadrer, drapeau, glisser, meilleurCap, niveau, projeter, socle } from './maquette.ts'
import type { FichierCourse } from './moteur/index.ts'
import { type EcartVous, type Voiture, heures, passages, situer, tourA, voiture } from './piste.ts'
import { ETATS, encreSur, famille, phraseEcart } from './textes.ts'

/** Au-dessus de cette largeur, l'écran d'ordinateur : les mesures et les mâts de grande taille. */
const ORDINATEUR = '(min-width: 1101px)'
/** Mâts des voitures selon leur rang, puis du vrai pilote et de « Vous » ; marges autour du circuit ; hauteur de référence. */
const TAILLES = {
  ordinateur: { mats: [26, 48, 70], reel: 90, vous: 122, marges: { x: 27, haut: 96, bas: 82 }, reference: 580, oeil: 0.8, suzuka: 0.6 },
  telephone: { mats: [16, 33, 50], reel: 68, vous: 100, marges: { x: 28, haut: 60, bas: 28 }, reference: 420, oeil: 0.85, suzuka: -1.7 },
}
const DESSUS = 1.4
const [HAUT_MIN, HAUT_MAX] = [0.35, 1.45]
const ZOOM = 2.5
/** En suivant une voiture : sa place dans la scène, et le grossissement des drapeaux. */
const SUIVI = { x: 0.48, y: 0.62, taille: 1.25 }
const PAS_BOUTON = Math.PI / 6
const PAR_PIXEL = 0.005
const VUE_MS = 700
const TRAINEE = 0.035
/** Rayon d'un geste au doigt ou à la souris. */
const GESTE_PX = 24
const DOUBLE = 'double'
const PETIT = { hauteur: 20, corps: 13, marge: 7, rayon: 6 }
const GRAND = { hauteur: 27, corps: 16, marge: 9, rayon: 8 }
const BLOC = 6

interface Oeil { cap: number; haut: number; zoom: number }
type Mode = 'circuit' | 'suivre' | 'dessus'

interface Props {
  fichier: FichierCourse
  code: string
  /** Heures du double et tours d'arrêt choisis ; null avec le vrai plan. */
  double: { T: Float64Array; arrets: Set<number> } | null
  ecart: ((u: number) => EcartVous | null) | null
  horloge: Horloge
}

const reduit = () => matchMedia(MOUVEMENT_REDUIT).matches
const melanger = (a: number, b: number, r: number) => a + (b - a) * r
let pinceau: CanvasRenderingContext2D | null = null
function mesurer(texte: string, corps: number): number {
  pinceau ??= document.createElement('canvas').getContext('2d')!
  pinceau.font = `640 ${corps}px Sofia, system-ui, sans-serif`
  return pinceau.measureText(texte).width
}

/** La course sur une maquette du circuit, qu'on fait tourner. Le relief n'est pas mesuré : voir maquette.ts. */
export function Scene({ fichier, code, double, ecart, horloge }: Props) {
  const boite = useRef<HTMLDivElement>(null)
  const [taille, setTaille] = useState<{ l: number; h: number } | null>(null)
  const [grand, setGrand] = useState(() => matchMedia(ORDINATEUR).matches)
  const [mode, setMode] = useState<Mode>('circuit')
  const [police, setPolice] = useState(false)
  const [infos, setInfos] = useState({ reel: false, double: false, etat: '' })
  const sol = useRef<SVGGElement>(null)
  const vif = useRef<SVGGElement>(null)
  const ombre = useRef<SVGPathElement>(null)
  const arrivee = useRef<SVGPathElement>(null)
  const phrase = useRef<HTMLParagraphElement>(null)
  const elements = useRef(new Map<string, Element>())
  const largeurs = useRef(new Map<string, number>())
  const mats = useRef(new Map<string, number>())
  const places = useRef(new Map<string, { x: number; y: number; cadre: Cadre }>())
  const designe = useRef<string | null>(null)
  const glisse = useRef<{ x: number; y: number; bouge: boolean } | null>(null)

  const s = useMemo(() => socle(fichier.trace), [fichier])
  const voitures = useMemo(() => new Map(fichier.pilotes.map((p) => [p.code, voiture(heures(p), passages(p), p.etat_piste)])), [fichier])
  const fiche = (c: string) => fichier.pilotes.find((p) => p.code === c)!
  const etat = fiche(code).etat_piste
  const nom = famille(fiche(code).nom, code)
  const coequipier = fichier.pilotes.find((p) => p.code !== code && p.ecurie === fiche(code).ecurie)?.code ?? null
  const reelle = voitures.get(code)!
  const copie = useMemo((): Voiture | null => double && voiture(double.T, double.arrets, etat), [double, etat])

  const T = TAILLES[grand ? 'ordinateur' : 'telephone']
  /** Une scène moins haute que l'écran de référence a des mâts et des marges plus courts. */
  const k = taille ? Math.min(Math.max(taille.h / T.reference, 0.72), 1) : 1
  const gros = Math.max(k, 0.92)
  const cadre = useMemo((): Cadre | null => taille && {
    x0: T.marges.x, y0: T.marges.haut * k, x1: taille.l - T.marges.x, y1: taille.h - T.marges.bas,
  }, [taille, T, k])
  const pret = cadre !== null
  const depart = useMemo(() => {
    const haut = T.oeil
    const cap = !cadre ? 0 : fichier.course.circuit === 'Suzuka' ? T.suzuka : meilleurCap(s, haut, cadre)
    return { cap, haut, echelle: cadre ? cadrer(s, { cap, haut }, cadre).echelle : 1 }
  }, [s, T, pret])
  const oeil = useRef<Oeil>({ cap: 0, haut: 0.8, zoom: 0 })
  const trajet = useRef<{ de: Oeil; vers: Oeil; debut: number } | null>(null)
  const projection = useRef<Projection | null>(null)
  const derniere = useRef(0)

  const el = <E extends Element>(cle: string) => elements.current.get(cle) as E | undefined
  const garder = (cle: string) => (e: Element | null) => {
    if (e) elements.current.set(cle, e)
    else elements.current.delete(cle)
  }
  const style = (c: string) => (c === code || c === DOUBLE ? GRAND : PETIT)
  const etiqueter = (cle: string) => {
    const [texte, rect] = [el<SVGTextElement>(`texte ${cle}`), el<SVGRectElement>(`rect ${cle}`)]
    if (!texte || !rect) return
    const { corps, marge } = style(cle)
    const mots = cle === DOUBLE ? 'Vous' : cle === code ? (double ? `${nom} en vrai` : nom) : cle === designe.current ? famille(fiche(cle).nom, cle) : cle
    const largeur = Math.ceil(mesurer(mots, corps) + 2 * marge)
    texte.textContent = mots
    texte.setAttribute('x', (largeur / 2).toFixed(1))
    rect.setAttribute('width', String(largeur))
    largeurs.current.set(cle, largeur)
  }

  /** Tout ce qui dépend de l'angle et de la taille, et de rien d'autre. */
  const reprojeter = () => {
    if (!cadre) return
    const { cap, haut, zoom } = oeil.current
    const camera = cadrer(s, { cap, haut }, cadre)
    const p = projeter(s, { cap, haut }, { ...camera, echelle: Math.exp(melanger(Math.log(camera.echelle), Math.log(ZOOM * depart.echelle), zoom)) })
    projection.current = p
    ombre.current!.setAttribute('d', p.ombre)
    p.blocs.forEach(({ flanc, dessus }, i) => {
      el(`flanc ${i}`)!.setAttribute('d', flanc)
      el(`dessus ${i}`)!.setAttribute('d', dessus)
    })
    arrivee.current!.setAttribute('d', p.arrivee)
    arrivee.current!.style.strokeWidth = String(3 * melanger(1, 2, zoom))
    for (const c of [...voitures.keys(), DOUBLE]) {
      const rayon = style(c).rayon * gros * melanger(1, SUIVI.taille, zoom)
      el(`voiture ${c}`)?.setAttribute('rx', rayon.toFixed(1))
      el(`voiture ${c}`)?.setAttribute('ry', (rayon * Math.max(Math.sin(haut), 0.45)).toFixed(1))
    }
  }

  const dessiner = (ms: number | null) => {
    if (trajet.current) {
      const { de, vers, debut } = trajet.current
      const r = Math.min((performance.now() - debut) / VUE_MS, 1)
      const doux = 1 - (1 - r) ** 3
      oeil.current = { cap: melanger(de.cap, vers.cap, doux), haut: melanger(de.haut, vers.haut, doux), zoom: melanger(de.zoom, vers.zoom, doux) }
      if (r === 1) trajet.current = null
      projection.current = null
    }
    if (!projection.current) reprojeter()
    const p = projection.current as Projection | null
    if (!p || !taille) return
    const { u, fin } = horloge
    const n = Math.min(Math.floor(u.current), fin - 1)
    const t = reelle.T[n] + (u.current - n) * (reelle.T[n + 1] - reelle.T[n])
    const vues = [...voitures, ...(copie ? [[DOUBLE, copie] as const] : [])].flatMap(([cle, v]) => {
      const place = situer(v, t)
      return place ? [{ cle, ...place, avance: tourA(v.T, t) + place.fraction }] : []
    })
    const trouver = (cle: string) => vues.find((v) => v.cle === cle)
    const { zoom } = oeil.current
    const suivi = trouver(DOUBLE) ?? trouver(code)
    if (suivi) derniere.current = suivi.fraction
    const centre = p.point(derniere.current)
    const [dx, dy] = [zoom * (SUIVI.x * taille.l - centre.x), zoom * (SUIVI.y * taille.h - centre.y)]
    for (const g of [sol, vif]) g.current!.setAttribute('transform', `translate(${dx.toFixed(1)} ${dy.toFixed(1)})`)

    const g = gros * melanger(1, SUIVI.taille, zoom)
    const fenetre = { x0: -dx, y0: -dy, x1: taille.l - dx, y1: taille.h - dy }
    const rangs = new Map(vues.filter((v) => v.cle !== DOUBLE).sort((a, b) => b.avance - a.avance).map((v, i) => [v.cle, i + 1]))
    const poses: { cle: string; loin: number }[] = []
    places.current.clear()
    for (const cle of [...voitures.keys(), DOUBLE]) {
      const [auto, fanion] = [el<SVGElement>(`voiture ${cle}`), el<SVGElement>(`drapeau ${cle}`)]
      if (!auto || !fanion) continue
      const vue = trouver(cle)
      const cible = cle === DOUBLE ? T.vous : cle === code ? T.reel : T.mats[niveau(rangs.get(cle) ?? 0)]
      const mat = ms === null || !mats.current.has(cle) ? cible : glisser(mats.current.get(cle)!, cible, ms)
      const largeur = largeurs.current.get(cle)! * g
      const d = vue && !vue.auxStands ? drapeau(p, vue.fraction, mat * k * melanger(1, SUIVI.taille, zoom), largeur, fenetre) : null
      auto.style.display = fanion.style.display = d ? '' : 'none'
      if (!d) {
        mats.current.delete(cle)
        continue
      }
      mats.current.set(cle, mat)
      const { pied, tete, gauche } = d
      auto.setAttribute('cx', pied.x.toFixed(1))
      auto.setAttribute('cy', pied.y.toFixed(1))
      el(`mat ${cle}`)!.setAttribute('d', `M${pied.x.toFixed(1)} ${pied.y.toFixed(1)}L${tete.x.toFixed(1)} ${tete.y.toFixed(1)}`)
      el(`fanion ${cle}`)!.setAttribute('transform', `translate(${gauche.toFixed(1)} ${tete.y.toFixed(1)}) scale(${g.toFixed(3)})`)
      places.current.set(cle, { x: pied.x + dx, y: pied.y + dy, cadre: { x0: gauche + dx, y0: tete.y + dy, x1: gauche + dx + largeur, y1: tete.y + dy + style(cle).hauteur * g } })
      poses.push({ cle, loin: pied.loin })
    }
    // Du plus loin au plus proche, puis le vrai pilote, puis « Vous », puis celle qu'on désigne.
    const devant = (cle: string) => (cle === designe.current ? 3 : cle === DOUBLE ? 2 : cle === code ? 1 : 0)
    poses.sort((a, b) => devant(a.cle) - devant(b.cle) || b.loin - a.loin)
    for (const sorte of ['voiture', 'drapeau']) {
      let apres: Element | null = null
      for (let i = poses.length - 1; i >= 0; i--) {
        const e: Element = el(`${sorte} ${poses[i].cle}`)!
        if (e.nextElementSibling !== apres) e.parentNode!.insertBefore(e, apres)
        apres = e
      }
    }
    for (const cle of [code, DOUBLE]) {
      const vue = trouver(cle)
      const visible = vue && !vue.auxStands
      const debut = visible ? Math.max(vue.fraction - TRAINEE, vue.avance < 2 ? 0 : -1) : 0
      const points = visible ? Array.from({ length: 13 }, (_, i) => p.point(melanger(debut, vue.fraction, i / 12))) : []
      const chemin = points.length ? `M${points.map(({ x, y }) => `${x.toFixed(1)} ${y.toFixed(1)}`).join('L')}` : ''
      const epais = points.length ? Math.max(points[12].echelle * 0.0125, 4) : 0
      for (const [filet, ajout] of [['filet', 3], ['trainee', 0]] as const) {
        const e = el<SVGPathElement>(`${filet} ${cle}`)
        e?.setAttribute('d', chemin)
        e?.setAttribute('stroke-width', (epais + ajout).toFixed(1))
      }
    }
    const texte = phraseEcart(nom, ecart?.(u.current) ?? null)
    if (phrase.current!.textContent !== texte) phrase.current!.textContent = texte
    const vu = { reel: trouver(code)?.auxStands ?? false, double: trouver(DOUBLE)?.auxStands ?? false, etat: etat[tourAffiche(u.current, fin) - 1] ?? '' }
    setInfos((avant) => (avant.reel === vu.reel && avant.double === vu.double && avant.etat === vu.etat ? avant : vu))
  }

  // Les images d'un changement de vue ou d'un geste ; en lecture, celles de la course suffisent.
  const enLecture = useRef(false)
  const attente = useRef(0)
  const peindre = useRef(dessiner)
  const animer = () => {
    cancelAnimationFrame(attente.current)
    attente.current = requestAnimationFrame(() => {
      if (!enLecture.current) peindre.current(null)
      if (trajet.current) animer()
    })
  }
  const viser = (vers: Partial<Oeil>) => {
    const but = { ...(trajet.current?.vers ?? oeil.current), ...vers }
    if (reduit()) {
      trajet.current = null
      oeil.current = but
      projection.current = null
    } else trajet.current = { de: oeil.current, vers: but, debut: performance.now() }
    animer()
  }

  useLayoutEffect(() => {
    const lire = () => {
      const { clientWidth: l, clientHeight: h } = boite.current!
      setTaille((avant) => (avant?.l === l && avant.h === h ? avant : { l, h }))
      setGrand(matchMedia(ORDINATEUR).matches)
    }
    lire()
    const guetteur = new ResizeObserver(lire)
    guetteur.observe(boite.current!)
    document.fonts.ready.then(() => setPolice(true))
    return () => {
      guetteur.disconnect()
      cancelAnimationFrame(attente.current)
    }
  }, [])
  useLayoutEffect(() => {
    trajet.current = null
    oeil.current = { ...depart, zoom: 0 }
    setMode('circuit')
  }, [depart])
  useLayoutEffect(() => {
    projection.current = null
  }, [cadre, depart, copie])
  useLayoutEffect(() => {
    for (const c of [...voitures.keys(), DOUBLE]) etiqueter(c)
  }, [voitures, code, copie, police])
  useEffect(() => {
    peindre.current = dessiner
    horloge.peintre.current = dessiner
    enLecture.current = horloge.lecture
    dessiner(horloge.lecture ? 0 : null)
  })

  /** Le même angle, à un tour près, le plus proche de celui d'aujourd'hui. */
  const proche = (cap: number) => cap + 2 * Math.PI * Math.round(((trajet.current?.vers ?? oeil.current).cap - cap) / (2 * Math.PI))
  const VUES: [Mode, string, () => Partial<Oeil>][] = [
    ['circuit', 'Tout le circuit', () => ({ cap: proche(depart.cap), haut: depart.haut, zoom: 0 })],
    ['suivre', `Suivre ${nom}`, () => ({ haut: depart.haut, zoom: 1 })],
    ['dessus', 'Du dessus', () => ({ haut: DESSUS, zoom: 0 })],
  ]

  const designer = (e: PointerEvent<SVGSVGElement>) => {
    const { left, top } = e.currentTarget.getBoundingClientRect()
    const [x, y] = [e.clientX - left, e.clientY - top]
    const petits = [...places.current].filter(([c]) => c !== DOUBLE && c !== code)
    const surDrapeau = petits.filter(([, p]) => x >= p.cadre.x0 && x <= p.cadre.x1 && y >= p.cadre.y0 && y <= p.cadre.y1).at(-1)?.[0]
    const [cle, d] = petits.map(([c, p]) => [c, Math.hypot(p.x - x, p.y - y)] as const).reduce((a, b) => (b[1] < a[1] ? b : a), ['', Infinity] as const)
    montrer(surDrapeau ?? (d < GESTE_PX ? cle : null))
  }
  const montrer = (cle: string | null) => {
    if (cle === designe.current) return
    const avant = designe.current
    designe.current = cle
    for (const c of [avant, cle]) if (c) etiqueter(c)
    if (!enLecture.current) animer()
  }
  const tourner = (e: PointerEvent<SVGSVGElement>) => {
    const g = glisse.current
    if (!g) {
      if (e.pointerType === 'mouse') designer(e)
      return
    }
    const [dx, dy] = [e.clientX - g.x, e.clientY - g.y]
    if (!g.bouge && Math.hypot(dx, dy) < 4) return
    glisse.current = { x: e.clientX, y: e.clientY, bouge: true }
    const { cap, haut } = oeil.current
    const { zoom } = trajet.current?.vers ?? oeil.current
    trajet.current = null
    const incline = e.pointerType === 'mouse' ? Math.min(Math.max(haut + dy * PAR_PIXEL, HAUT_MIN), HAUT_MAX) : haut
    oeil.current = { cap: cap + dx * PAR_PIXEL, haut: incline, zoom }
    if (mode === 'dessus' && incline < 1.25) setMode('circuit')
    projection.current = null
    animer()
  }
  const lacher = () => {
    glisse.current = null
  }

  const affiche = tourAffiche(horloge.u.current, horloge.fin)
  const neutre = ETATS[infos.etat]
  const ordre = [...fichier.pilotes.filter((p) => p.code !== code).map((p) => p.code), code, ...(copie ? [DOUBLE] : [])]
  const classe = (c: string) => (c === DOUBLE ? ' vous' : c === code ? ' reel' : c === coequipier ? ' coequipier' : '')
  const couleur = (c: string) => (c === DOUBLE ? undefined : `#${fiche(c).couleur}`)
  return (
    <section className="scene" aria-labelledby="t-scene" ref={boite}>
      <h2 id="t-scene" className="invisible">Sur le circuit</h2>
      <svg className="sol" aria-hidden="true">
        <g ref={sol}>
          <path ref={ombre} className="ombre" />
          {Array.from({ length: Math.ceil(fichier.trace.length / BLOC) }, (_, i) => (
            <g key={i}><path ref={garder(`flanc ${i}`)} className="flanc" /><path ref={garder(`dessus ${i}`)} className="dessus" /></g>
          ))}
          <path ref={arrivee} className="arrivee" />
        </g>
      </svg>
      <svg className="vif" role="img" aria-label={`Maquette du circuit et position des voitures au tour ${affiche}`}
        onPointerDown={(e) => {
          designer(e)
          e.currentTarget.setPointerCapture(e.pointerId)
          glisse.current = { x: e.clientX, y: e.clientY, bouge: false }
        }} onPointerMove={tourner} onPointerUp={lacher} onPointerCancel={lacher} onPointerLeave={(e) => {
          if (e.pointerType === 'mouse') montrer(null)
        }}>
        <g ref={vif}>
          <g className="trainees">
            {[code, ...(copie ? [DOUBLE] : [])].map((c) => (
              <g key={c}><path ref={garder(`filet ${c}`)} className="filet" /><path ref={garder(`trainee ${c}`)} className="trainee" stroke={couleur(c) ?? '#fff'} /></g>
            ))}
          </g>
          <g>{ordre.map((c) => <ellipse key={c} ref={garder(`voiture ${c}`)} className={`voiture${classe(c)}`} fill={couleur(c)} />)}</g>
          <g>
            {ordre.map((c) => {
              const { hauteur, corps } = style(c)
              return (
                <g key={c} ref={garder(`drapeau ${c}`)} className={`drapeau${classe(c)}`}>
                  <path ref={garder(`mat ${c}`)} className="mat" />
                  <g ref={garder(`fanion ${c}`)}>
                    <rect ref={garder(`rect ${c}`)} height={hauteur} fill={couleur(c)} />
                    <text ref={garder(`texte ${c}`)} y={hauteur / 2} fontSize={corps} fill={c === DOUBLE ? undefined : encreSur(fiche(c).couleur!).encre} />
                  </g>
                </g>
              )
            })}
          </g>
        </g>
      </svg>
      <div className="vues">
        <div className="points-de-vue" role="group" aria-label="Point de vue">
          {VUES.map(([m, texte, vers]) => (
            <button key={m} type="button" aria-pressed={mode === m} onClick={() => {
              setMode(m)
              viser(vers())
            }}>{texte}</button>
          ))}
        </div>
        <div className="tourner">
          {([['gauche', -1, 'M5 6H2V3M2.4 6a6 6 0 1 1 .3 4.6'], ['droite', 1, 'M11 6h3V3m-.4 3a6 6 0 1 0-.3 4.6']] as const).map(([cote, sens, trait]) => (
            <button key={cote} type="button" aria-label={`Tourner à ${cote}`} title={`Tourner à ${cote}`}
              onClick={() => viser({ cap: (trajet.current?.vers ?? oeil.current).cap + sens * PAS_BOUTON })}>
              <svg viewBox="0 0 16 16" aria-hidden="true"><path d={trait} /></svg>
            </button>
          ))}
        </div>
      </div>
      <div className="dire">
        {neutre && <p className={`etat-${infos.etat}`}>{neutre.nom}</p>}
        {infos.reel && <p>{nom}, vraie course : aux stands</p>}
        {infos.double && <p>{nom}, votre plan : aux stands</p>}
        <p ref={phrase} className="ecart-vous" />
      </div>
    </section>
  )
}
