import { type PointerEvent, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { t } from './langue.ts'
import { type Horloge, MOUVEMENT_REDUIT, tourAffiche } from './lecture.tsx'
import { type Cadre, type Projection, cadrer, drapeau, glisser, meilleurCap, niveau, projeter, socle } from './maquette.ts'
import type { FichierCourse } from './moteur/index.ts'
import { type EcartVous, type Neutre, type Voiture, heures, passages, situer, tourA, trouverCoequipier, voiture } from './piste.ts'
import { encreSur, famille, phraseEcart } from './textes.ts'

const TELEPHONE = '(max-width: 640px)'
/**
 * Mâts des voitures selon leur rang, puis du vrai pilote et de « Vous ». rangee : hauteur de la rangée posée sous le dessin, que
 * les marges comptent. plafond : ligne de la phrase d'écart, où les drapeaux ne montent pas. proches : nombre de voitures qui gardent leur drapeau, les plus proches du pilote ; les autres sont des points.
 */
const TAILLES = {
  ordinateur: {
    mats: [26, 48, 70], reel: 90, vous: 122, marges: { x: 27, haut: 96, bas: 82 }, reference: 580, rangee: 48, plafond: 0, oeil: 0.8, suzuka: 0.6, suivi: { x: 0.48, y: 0.62 },
    proches: Infinity, petit: { hauteur: 20, corps: 13, marge: 7, rayon: 6 }, gros: { hauteur: 27, corps: 16, marge: 9, rayon: 8 },
  },
  telephone: {
    mats: [16, 33, 50], reel: 68, vous: 100, marges: { x: 28, haut: 46, bas: 24 }, reference: 382, rangee: 0, plafond: 22, oeil: 0.85, suzuka: -1.7, suivi: { x: 0.45, y: 0.6 },
    proches: 2, petit: { hauteur: 18, corps: 12, marge: 5, rayon: 4.5 }, gros: { hauteur: 23, corps: 15, marge: 7, rayon: 6.5 },
  },
}
const DESSUS = 1.4
const [HAUT_MIN, HAUT_MAX] = [0.35, 1.45]
const ZOOM = 2.5
/** Grossissement des drapeaux quand on suit une voiture. */
const GROSSI = 1.25
const PAS_BOUTON = Math.PI / 6
const PAR_PIXEL = 0.005
const VUE_MS = 700
const TRAINEE = 0.035
/** Rayon d'un geste au doigt ou à la souris. */
const GESTE_PX = 24
const DOUBLE = 'double'
const BLOC = 6
/** Avant de changer un drapeau de côté ou de voisin : le temps qu'il garde, et l'avance qu'il faut. */
const [COTE_MS, VOISIN] = [1500, 0.004]

interface Oeil { cap: number; haut: number; zoom: number }
type Mode = 'circuit' | 'suivre' | 'dessus'

interface Props {
  fichier: FichierCourse
  code: string
  /** Heures du double et tours d'arrêt choisis ; null avec le vrai plan. */
  double: { T: Float64Array; arrets: Set<number> } | null
  ecart: ((u: number) => EcartVous | null) | null
  horloge: Horloge
  /** Pourquoi il n'y a rien à voir, quand le pilote n'a bouclé aucun tour. */
  absence: string | null
  legende: string
}
/** Sur téléphone, les cinq boutons tiennent sur une ligne : ce qui y reste pour les trois textes, une fois ôtés les deux carrés de 44 px et les marges. */
const RANGEE_PX = 2 * 44 + 4 * 4 + 3 * 8
/** Entre un drapeau et le bord de l'écran : au moins 4 px, arrondis compris. */
const MARGE_PX = 5

const reduit = () => matchMedia(MOUVEMENT_REDUIT).matches
const melanger = (a: number, b: number, r: number) => a + (b - a) * r
let pinceau: CanvasRenderingContext2D | null = null
function mesurer(texte: string, corps: number, graisse = 640): number {
  pinceau ??= document.createElement('canvas').getContext('2d')!
  pinceau.font = `${graisse} ${corps}px Sofia, system-ui, sans-serif`
  return pinceau.measureText(texte).width
}

interface Boite { x0: number; y0: number; x1: number; y1: number }
const commune = (a: Boite, b: Boite) => Math.max(Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), 0) * Math.max(Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0), 0)

/** La course sur une maquette du circuit, qu'on fait tourner. Le relief n'est pas mesuré : voir maquette.ts. */
export function Scene({ fichier, code, double, ecart, horloge, absence, legende }: Props) {
  const boite = useRef<HTMLDivElement>(null)
  const dessin = useRef<SVGSVGElement>(null)
  /** Largeur et hauteur de la scène, et ce que le dessin prend de chaque côté pour aller au bord de la fenêtre. */
  const [taille, setTaille] = useState<{ l: number; h: number; bord: number } | null>(null)
  const [petit, setPetit] = useState(() => matchMedia(TELEPHONE).matches)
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
  const places = useRef(new Map<string, { x: number; y: number; cadre: Boite | null }>())
  const cote = useRef({ gauche: false, depuis: Infinity, part: 0 })
  const voisins = useRef<string[]>([])
  const designe = useRef<string | null>(null)
  const glisse = useRef<{ x: number; y: number; bouge: boolean } | null>(null)

  const s = useMemo(() => socle(fichier.trace), [fichier])
  const voitures = useMemo(() => new Map(fichier.pilotes.map((p) => [p.code, voiture(heures(p), passages(p), p.etat_piste)])), [fichier])
  const fiche = (c: string) => fichier.pilotes.find((p) => p.code === c)!
  const etat = fiche(code).etat_piste
  const nom = famille(fiche(code).nom, code)
  const coequipier = trouverCoequipier(fichier, code)?.code
  const reelle = voitures.get(code)!
  const copie = useMemo((): Voiture | null => double && voiture(double.T, double.arrets, etat), [double, etat])

  const T = TAILLES[petit ? 'telephone' : 'ordinateur']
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
  const style = (c: string) => (c === code || c === DOUBLE ? T.gros : T.petit)
  const etiqueter = (cle: string) => {
    const [texte, rect] = [el<SVGTextElement>(`texte ${cle}`), el<SVGRectElement>(`rect ${cle}`)]
    if (!texte || !rect) return
    const { corps, marge } = style(cle)
    const mots = cle === DOUBLE ? t.scene.vous : cle === code ? (double ? (petit ? t.scene.enVrai : t.scene.nomEnVrai(nom)) : nom) : cle === designe.current ? famille(fiche(cle).nom, cle) : cle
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
    const poser = (nom: string, blocs: Projection['blocs']) => blocs.forEach(({ flanc, dessus, bords }, i) => {
      el(`flanc ${nom}${i}`)!.setAttribute('d', flanc)
      el(`dessus ${nom}${i}`)!.setAttribute('d', dessus)
      el(`bords ${nom}${i}`)!.setAttribute('d', bords)
    })
    poser('', p.blocs)
    poser('pont ', p.blocs.filter((b) => b.pont))
    arrivee.current!.setAttribute('d', p.arrivee)
    arrivee.current!.style.strokeWidth = String(3 * melanger(1, 2, zoom))
    for (const c of [...voitures.keys(), DOUBLE]) {
      const rayon = style(c).rayon * gros * melanger(1, GROSSI, zoom)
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
    const [dx, dy] = [zoom * (T.suivi.x * taille.l - centre.x), zoom * (T.suivi.y * taille.h - centre.y)]
    for (const g of [sol, vif]) g.current!.setAttribute('transform', `translate(${(taille.bord + dx).toFixed(1)} ${dy.toFixed(1)})`)

    const g = gros * melanger(1, GROSSI, zoom)
    const fenetre = { x0: -taille.bord - dx, y0: T.plafond - dy, x1: taille.l + taille.bord - dx, y1: taille.h - T.rangee - dy }
    const rangs = new Map(vues.filter((v) => v.cle !== DOUBLE).sort((a, b) => b.avance - a.avance).map((v, i) => [v.cle, i + 1]))
    const distance = (f: number) => (suivi ? Math.min(Math.abs(suivi.fraction - f), 1 - Math.abs(suivi.fraction - f)) : 0)
    // Une voiture ne prend la place d'une autre que si elle est nettement plus proche : les drapeaux ne clignotent pas.
    const eloignement = (v: (typeof vues)[number]) => distance(v.fraction) - (voisins.current.includes(v.cle) ? VOISIN : 0)
    const autres = vues.filter((v) => v.cle !== code && v.cle !== DOUBLE && !v.auxStands)
    if (Number.isFinite(T.proches)) voisins.current = autres.sort((a, b) => eloignement(a) - eloignement(b)).slice(0, T.proches).map((v) => v.cle)
    const aDrapeau = (cle: string) => !Number.isFinite(T.proches) || cle === code || cle === DOUBLE || cle === designe.current || voisins.current.includes(cle)
    const poses: { cle: string; loin: number; enHaut: boolean }[] = []
    const boites = new Map<string, Boite & { tete: number }>()
    places.current.clear()
    for (const cle of [...voitures.keys(), DOUBLE]) {
      const [auto, fanion] = [el<SVGElement>(`auto ${cle}`)!, el<SVGElement>(`fanion ${cle}`)!]
      const vue = trouver(cle)
      const cible = cle === DOUBLE ? T.vous : cle === code ? T.reel : T.mats[niveau(rangs.get(cle) ?? 0)]
      const mat = ms === null || !mats.current.has(cle) ? cible : glisser(mats.current.get(cle)!, cible, ms)
      const largeur = largeurs.current.get(cle)! * g
      const d = vue && !vue.auxStands ? drapeau(p, vue.fraction, mat * k * melanger(1, GROSSI, zoom), largeur, fenetre) : null
      const drape = d !== null && aDrapeau(cle)
      auto.style.display = d ? '' : 'none'
      fanion.style.display = drape ? '' : 'none'
      if (!d) {
        mats.current.delete(cle)
        continue
      }
      mats.current.set(cle, mat)
      const { pied, tete } = d
      const gauche = Math.min(Math.max(d.gauche, fenetre.x0 + MARGE_PX), fenetre.x1 - MARGE_PX - largeur)
      el(`voiture ${cle}`)!.setAttribute('cx', pied.x.toFixed(1))
      el(`voiture ${cle}`)!.setAttribute('cy', pied.y.toFixed(1))
      el(`mat ${cle}`)!.setAttribute('d', drape ? `M${pied.x.toFixed(1)} ${pied.y.toFixed(1)}L${tete.x.toFixed(1)} ${tete.y.toFixed(1)}` : '')
      if (drape) boites.set(cle, { x0: gauche, y0: tete.y, x1: gauche + largeur, y1: tete.y + style(cle).hauteur * g, tete: tete.x })
      places.current.set(cle, { x: pied.x + dx, y: pied.y + dy, cadre: null })
      poses.push({ cle, loin: pied.loin, enHaut: p.etage(vue!.fraction) !== 'dessous' })
    }
    ecarter(boites.get(code), boites.get(DOUBLE), fenetre.x0 + MARGE_PX, ms)
    for (const [cle, b] of boites) {
      el(`fanion ${cle}`)!.setAttribute('transform', `translate(${b.x0.toFixed(1)} ${b.y0.toFixed(1)}) scale(${g.toFixed(3)})`)
      places.current.get(cle)!.cadre = { x0: b.x0 + dx, y0: b.y0 + dy, x1: b.x1 + dx, y1: b.y1 + dy }
    }
    // Du plus loin au plus proche, puis le vrai pilote, puis « Vous », puis celle qu'on désigne.
    const devant = (cle: string) => (cle === designe.current ? 3 : cle === DOUBLE ? 2 : cle === code ? 1 : 0)
    poses.sort((a, b) => devant(a.cle) - devant(b.cle) || b.loin - a.loin)
    // Sous le pont, puis sur le pont ou devant lui ; les drapeaux passent par-dessus tout.
    for (const [etage, sorte, lot] of [['bas', 'auto', poses.filter((q) => !q.enHaut)], ['haut', 'auto', poses.filter((q) => q.enHaut)], ['drapeaux', 'fanion', poses]] as const) {
      const parent = el(etage)!
      let apres: Element | null = null
      for (let i = lot.length - 1; i >= 0; i--) {
        const e: Element = el(`${sorte} ${lot[i].cle}`)!
        if (e.parentNode !== parent || e.nextElementSibling !== apres) parent.insertBefore(e, apres)
        apres = e
      }
    }
    for (const cle of [code, DOUBLE]) {
      const vue = trouver(cle)
      const visible = vue && !vue.auxStands
      const debut = visible ? Math.max(vue.fraction - TRAINEE, vue.avance < 2 ? 0 : -1) : 0
      const points = visible ? Array.from({ length: 13 }, (_, i) => {
        const f = melanger(debut, vue.fraction, i / 12)
        return { ...p.point(f), pont: p.etage(f) === 'pont' }
      }) : []
      const epais = points.length ? Math.max(points[12].echelle * 0.0125, 4) : 0
      const lettre = (i: number) => `${points[i].x.toFixed(1)} ${points[i].y.toFixed(1)}`
      /** Les morceaux de la traînée qui vont à cet étage ; celui qui monte sur le pont va aux deux. */
      const chemin = (garde: (a: boolean, b: boolean) => boolean) => points.map((q, i) => {
        if (!i || !garde(points[i - 1].pont, q.pont)) return ''
        return `${i > 1 && garde(points[i - 2].pont, points[i - 1].pont) ? '' : `M${lettre(i - 1)}`}L${lettre(i)}`
      }).join('')
      for (const [etage, d] of [['', chemin((a, b) => !(a && b))], ['haut ', chemin((a, b) => a || b)]]) {
        for (const [filet, ajout] of [['filet', 3], ['trainee', 0]] as const) {
          el(`${filet} ${etage}${cle}`)!.setAttribute('d', d)
          el(`${filet} ${etage}${cle}`)!.setAttribute('stroke-width', (epais + ajout).toFixed(1))
        }
      }
    }
    const texte = absence ?? phraseEcart(nom, ecart?.(u.current) ?? null)
    if (phrase.current!.textContent !== texte) phrase.current!.textContent = texte
    const vu = { reel: trouver(code)?.auxStands ?? false, double: trouver(DOUBLE)?.auxStands ?? false, etat: etat[tourAffiche(u.current, fin) - 1] ?? '' }
    setInfos((avant) => (avant.reel === vu.reel && avant.double === vu.double && avant.etat === vu.etat ? avant : vu))
  }

  /**
   * Quand « Vous » recouvre l'étiquette du vrai pilote, celle-ci glisse de l'autre côté de son mât. Elle y reste tant qu'elle n'y est
   * pas recouverte à son tour : pas d'aller-retour.
   */
  const ecarter = (reel: (Boite & { tete: number }) | undefined, vous: Boite | undefined, bordGauche: number, ms: number | null) => {
    const c = cote.current
    if (!reel || !vous) {
      cote.current = { gauche: false, depuis: Infinity, part: 0 }
      return
    }
    const largeur = reel.x1 - reel.x0
    const aGauche = { ...reel, x0: reel.tete - largeur, x1: reel.tete }
    const cotes = [commune(vous, reel), aGauche.x0 < bordGauche ? Infinity : commune(vous, aGauche)]
    c.depuis += ms ?? Infinity
    const [ici, la] = c.gauche ? cotes.toReversed() : cotes
    if (ici > 0 && la < ici / 2 && c.depuis >= COTE_MS) Object.assign(c, { gauche: !c.gauche, depuis: 0 })
    c.part = ms === null ? Number(c.gauche) : glisser(c.part, Number(c.gauche), ms)
    reel.x0 = Math.max(reel.x0 - (reel.x0 - aGauche.x0) * c.part, bordGauche)
    reel.x1 = reel.x0 + largeur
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
      const { left: bord, width: l } = boite.current!.getBoundingClientRect()
      const telephone = matchMedia(TELEPHONE).matches
      const h = dessin.current!.clientHeight + TAILLES[telephone ? 'telephone' : 'ordinateur'].rangee
      boite.current!.style.setProperty('--bord', `${bord}px`)
      setTaille((avant) => (avant?.l === l && avant.h === h && avant.bord === bord ? avant : { l, h, bord }))
      setPetit(telephone)
    }
    lire()
    addEventListener('resize', lire)
    const guetteur = new ResizeObserver(lire)
    guetteur.observe(boite.current!)
    document.fonts.ready.then(() => setPolice(true))
    return () => {
      removeEventListener('resize', lire)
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
  }, [voitures, code, copie, police, petit])
  useEffect(() => {
    peindre.current = dessiner
    horloge.peintre.current = dessiner
    enLecture.current = horloge.lecture
    dessiner(horloge.lecture ? 0 : null)
  })

  /** Le même angle, à un tour près, le plus proche de celui d'aujourd'hui. */
  const proche = (cap: number) => cap + 2 * Math.PI * Math.round(((trajet.current?.vers ?? oeil.current).cap - cap) / (2 * Math.PI))
  const suivreNom = `${t.scene.suivre} ${nom}`
  const VUES: [Mode, string, () => Partial<Oeil>][] = [
    ['circuit', t.scene.circuit, () => ({ cap: proche(depart.cap), haut: depart.haut, zoom: 0 })],
    ['suivre', petit && [t.scene.circuit, suivreNom, t.scene.dessus].reduce((t, x) => t + mesurer(x, 14, 400), RANGEE_PX) > (taille?.l ?? 0) ? t.scene.suivre : suivreNom, () => ({ haut: depart.haut, zoom: 1 })],
    ['dessus', t.scene.dessus, () => ({ haut: DESSUS, zoom: 0 })],
  ]

  const designer = (e: PointerEvent<SVGSVGElement>) => {
    const { left, top } = boite.current!.getBoundingClientRect()
    const [x, y] = [e.clientX - left, e.clientY - top]
    const petits = [...places.current].filter(([c]) => c !== DOUBLE && c !== code)
    const surDrapeau = petits.filter(([, { cadre: b }]) => b && x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1).at(-1)?.[0]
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
    // Au doigt, un geste plutôt vertical fait défiler la page : il ne tourne pas la maquette, même un peu.
    if (!g.bouge && e.pointerType !== 'mouse' && Math.abs(dx) <= Math.abs(dy)) return lacher()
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
  const neutre = absence ? undefined : t.etats[infos.etat as Neutre] as (typeof t.etats)[Neutre] | undefined
  const ordre = [...fichier.pilotes.filter((p) => p.code !== code).map((p) => p.code), code, DOUBLE]
  const classe = (c: string) => (c === DOUBLE ? ' vous' : c === code ? ' reel' : c === coequipier ? ' coequipier' : '')
  const couleur = (c: string) => (c === DOUBLE ? undefined : `#${fiche(c).couleur}`)
  const blocs = (n: number, pont = '') => Array.from({ length: n }, (_, i) => (
    <g key={i}>
      <path ref={garder(`flanc ${pont}${i}`)} className="flanc" /><path ref={garder(`dessus ${pont}${i}`)} className="dessus" /><path ref={garder(`bords ${pont}${i}`)} className="bords" />
    </g>
  ))
  const trainees = (etage = '') => (
    <g className="trainees">
      {[code, DOUBLE].map((c) => (
        <g key={c}><path ref={garder(`filet ${etage}${c}`)} className="filet" /><path ref={garder(`trainee ${etage}${c}`)} stroke={couleur(c) ?? '#fff'} /></g>
      ))}
    </g>
  )
  return (
    <section className="scene" aria-labelledby="t-scene" ref={boite}>
      <h2 id="t-scene" className="invisible">{t.scene.titre}</h2>
      <svg className="sol" aria-hidden="true">
        <g ref={sol}>
          <path ref={ombre} className="ombre" />
          {blocs(Math.ceil(fichier.trace.length / BLOC))}
          <path ref={arrivee} className="arrivee" />
        </g>
      </svg>
      <svg className="vif" ref={dessin} role="img" aria-label={t.scene.maquette(affiche)}
        onPointerDown={(e) => {
          designer(e)
          e.currentTarget.setPointerCapture(e.pointerId)
          glisse.current = { x: e.clientX, y: e.clientY, bouge: false }
        }} onPointerMove={tourner} onPointerUp={lacher} onPointerCancel={lacher} onPointerLeave={(e) => {
          if (e.pointerType === 'mouse') montrer(null)
        }}>
        {/* Les voitures passent d'un étage à l'autre sans React : elles sont donc toujours toutes là, cachées s'il le faut. */}
        <g ref={vif}>
          {trainees()}
          <g ref={garder('bas')}>
            {ordre.map((c) => (
              <g key={c} ref={garder(`auto ${c}`)} className={`auto${classe(c)}`}>
                <path ref={garder(`mat ${c}`)} className="mat" /><ellipse ref={garder(`voiture ${c}`)} fill={couleur(c)} />
              </g>
            ))}
          </g>
          {blocs(s.blocsPont.size, 'pont ')}
          {trainees('haut ')}
          <g ref={garder('haut')} />
          <g ref={garder('drapeaux')}>
            {ordre.map((c) => {
              const { hauteur, corps } = style(c)
              return (
                <g key={c} ref={garder(`fanion ${c}`)} className={`drapeau${classe(c)}`}>
                  <rect ref={garder(`rect ${c}`)} height={hauteur} fill={couleur(c)} />
                  <text ref={garder(`texte ${c}`)} y={hauteur / 2} fontSize={corps} fill={c === DOUBLE ? undefined : encreSur(fiche(c).couleur!).encre} />
                </g>
              )
            })}
          </g>
        </g>
      </svg>
      <div className="rangee">
        <div className="points-de-vue" role="group" aria-label={t.scene.pointDeVue}>
          {VUES.map(([m, texte, vers]) => (
            <button key={m} type="button" aria-pressed={mode === m} aria-label={m === 'suivre' ? suivreNom : undefined} disabled={m === 'suivre' && absence !== null} onClick={() => {
              setMode(m)
              viser(vers())
            }}>{texte}</button>
          ))}
        </div>
        <div className="tourner">
          {([['gauche', -1, 'M5 6H2V3M2.4 6a6 6 0 1 1 .3 4.6'], ['droite', 1, 'M11 6h3V3m-.4 3a6 6 0 1 0-.3 4.6']] as const).map(([vers, sens, trait]) => (
            <button key={vers} type="button" aria-label={t.scene.tourner[vers]} title={t.scene.tourner[vers]}
              onClick={() => viser({ cap: (trajet.current?.vers ?? oeil.current).cap + sens * PAS_BOUTON })}>
              <svg viewBox="0 0 16 16" aria-hidden="true"><path d={trait} /></svg>
            </button>
          ))}
        </div>
        <p className="legende-scene">{legende}</p>
        <div className="dire">
          <p className="etat">
            {neutre && <span className={`etat-${infos.etat}`}>{neutre.nom}</span>}
            {infos.reel && <span>{t.scene.auxStands(nom, double !== null)}</span>}
            {infos.double && <span>{t.scene.vousAuxStands}</span>}
          </p>
          <p ref={phrase} className="ecart-vous" />
        </div>
      </div>
    </section>
  )
}
