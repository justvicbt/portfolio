import { type MouseEvent, type ReactNode, type RefObject, memo, useMemo } from 'react'
import { tracer } from './dessin.ts'
import { t } from './langue.ts'
import { DESACTIVE, type Donnees, type Reglage, type Reseau, estVu } from './moteur/index.ts'
import { Poignee } from './Poignee.tsx'
import { type Cotes, type Disposition, type Rang, dessous } from './scene.ts'

interface Props {
  scene: RefObject<HTMLDivElement | null>
  d: Donnees
  cotes: Cotes
  disposition: Disposition
  reglage: Reglage
  scenario: number
  choix: number | null
  curseur: RefObject<HTMLInputElement | null>
  /** Ce que donnerait un cran de moins. */
  marge: string
  montrer: ReactNode
  onRegler: (cran: number) => void
  onOuvrir: (rang: number, depuis: HTMLElement) => void
  onTenir: (tenu: boolean) => void
  /** La fiche. */
  children: ReactNode
}

const placer = (x: number, y: number) => ({ transform: `translate(${x}px, ${y}px)` })

export function Scene({
  scene, d, cotes, disposition, reglage, scenario, choix, curseur, marge, montrer, onRegler, onOuvrir, onTenir, children,
}: Props) {
  const { rangs, places, bornes, hauteur } = disposition
  const cran = reglage[scenario]
  const saut = cotes.bande + cotes.air
  const traces = useMemo(() => d.reseaux.map(tracer), [d])
  const ligne = bornes[cran] + cotes.air
  const jamais = rangs[DESACTIVE]
  const large = cotes.format === 'large'
  const cliquer = (e: MouseEvent) => {
    const bouton = (e.target as Element).closest<HTMLElement>('[data-rang]')
    if (bouton) onOuvrir(Number(bouton.dataset.rang), bouton)
  }
  return (
    <div className="scene" ref={scene} style={{ height: hauteur }}>
      <div className="fond-jour" />
      <div className="fond-nuit" style={{ height: hauteur + 12, ...placer(0, ligne) }} />
      <ul>
        {rangs.map((r) => (
          <Ligne
            key={r.crans} rang={r} cotes={cotes} sous={dessous(r.crans, cran)} saut={saut}
            nom={r.crans ? t.cran(scenario, d.crans[scenario][r.crans - 1]) : cotes.format === 'etroit' ? t.jamaisCourt : t.jamaisLong}
            dit={r.crans ? t.ligne(t.seuil(scenario, d.crans[scenario][r.crans - 1]), r.parJour, r.reseaux) : t.ligneJamais(r.reseaux)}
          />
        ))}
      </ul>
      <div role="group" aria-label={t.reseaux} onClick={cliquer}>
        {d.reseaux.map((r) => {
          const { x, y, crans } = places[r.rang]
          const sous = dessous(crans, cran)
          return (
            <Dessin
              key={r.rang} reseau={r} trace={traces[r.rang]} cote={cotes.cote} x={x} y={y + (sous ? saut : 0)} choisi={choix === r.rang}
              etat={!sous ? 'vu' : estVu(r, reglage) ? 'ailleurs' : 'passe'}
            />
          )
        })}
      </div>
      <div className="bande" style={{ height: cotes.bande, ...placer(0, ligne) }}>
        {large && (
          <p className="sous-seuil" style={{ width: cotes.xPoignee - 24 }}>
            {cran === DESACTIVE ? t.personne : t.sousLeSeuil}<br /><span className="discret">{t.disque}</span>
          </p>
        )}
        <Poignee
          curseur={curseur} cotes={cotes} bornes={bornes} cran={cran} nom={t.curseur(scenario)}
          valeur={t.seuil(scenario, d.crans[scenario][cran] ?? null)} onRegler={onRegler} onTenir={onTenir}
        />
        {large && <p className="marge" style={{ left: cotes.xPoignee + cotes.poignee + 24 }}>{marge}</p>}
      </div>
      {large && (
        <div className="jamais nuit" style={{ left: cotes.xCarres, height: jamais.hauteur, ...placer(0, jamais.y + saut) }}>
          <p>{t.jamais(jamais.reseaux)}</p>
          {montrer}
        </div>
      )}
      {children}
    </div>
  )
}

interface PropsLigne { rang: Rang; cotes: Cotes; sous: boolean; saut: number; nom: string; dit: string }

const Ligne = memo(function Ligne({ rang, cotes, sous, saut, nom, dit }: PropsLigne) {
  return (
    <li className={sous ? 'ligne sous' : 'ligne'} style={{ height: rang.hauteur, ...placer(0, rang.y + (sous ? saut : 0)) }}>
      <span className="invisible">{dit}</span>
      <span aria-hidden="true" className="cran" style={{ left: cotes.gauche, width: cotes.axe }}>{nom}</span>
      {rang.crans > 0 && (
        <>
          <span aria-hidden="true" className="nombre" style={{ left: cotes.xNombre, width: cotes.xCarres - cotes.xNombre - 8 }}>{t.nombre(rang.parJour)}</span>
          <svg aria-hidden="true" width={cotes.lCarres} height={rang.hauteur} style={{ left: cotes.xCarres }}>
            <path className="vains" d={rang.vains} /><path className="utiles" d={rang.utiles} />
          </svg>
        </>
      )}
    </li>
  )
}, (a, b) => a.rang === b.rang && a.sous === b.sous && a.nom === b.nom && a.saut === b.saut && a.dit === b.dit)

interface PropsDessin {
  reseau: Reseau
  trace: { traits: string; points: string }
  cote: number
  x: number
  y: number
  choisi: boolean
  /** Vu par le scénario affiché, vu par un autre seulement, ou par aucun. */
  etat: 'vu' | 'ailleurs' | 'passe'
}

/** Au-delà, les traits d'un petit dessin se confondent. */
const COMPTES_TRAITS = 14

const Dessin = memo(function Dessin({ reseau, trace, cote, x, y, choisi, etat }: PropsDessin) {
  const petit = cote < 20
  const { comptes } = reseau
  const gros = petit ? (comptes > 40 ? 1.4 : 2.2) : comptes > 40 ? 1.5 : comptes > 16 ? 2.4 : 3.2
  return (
    <button
      type="button" tabIndex={-1} data-rang={reseau.rang} aria-label={t.reseau(etat !== 'passe', comptes)}
      className={`dessin ${etat}${choisi ? ' choisi' : ''}`} style={{ width: cote, height: cote, ...placer(x, y) }}
    >
      <svg aria-hidden="true" viewBox="0 0 100 100" width={cote} height={cote}>
        {(!petit || comptes <= COMPTES_TRAITS) && <path d={trace.traits} strokeWidth="1" />}
        <path d={trace.points} strokeWidth={gros} />
      </svg>
    </button>
  )
})
