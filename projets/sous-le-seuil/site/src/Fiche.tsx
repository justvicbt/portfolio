import { useEffect, useRef } from 'react'
import { flecher, tracer } from './dessin.ts'
import { t } from './langue.ts'
import { type Donnees, type Reglage, type Reseau, SCENARIOS, conseil, estVu } from './moteur/index.ts'
import { type Cotes, type Disposition, dessous } from './scene.ts'

interface Props {
  d: Donnees
  reseau: Reseau
  reglage: Reglage
  cotes: Cotes
  disposition: Disposition
  /** Celui du scénario affiché. */
  cran: number
  ouverture: number
  /** Un autre réseau passe. */
  autre: boolean
  onFermer: () => void
  onAutre: () => void
  onEssayer: (scenario: number, cran: number) => void
}

const LARGEUR = 372
/** Hauteur d'une fiche ordinaire, pour qu'elle ne descende pas sous la scène. */
const HAUTEUR = { etroit: 470, autre: 500 }
const POINTE_PX = 10

export function Fiche({ d, reseau, reglage, cotes, disposition, cran, ouverture, autre, onFermer, onAutre, onEssayer }: Props) {
  const fiche = useRef<HTMLElement>(null)
  useEffect(() => fiche.current!.focus(), [ouverture])
  useEffect(() => {
    const echap = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onFermer()
    }
    addEventListener('keydown', echap)
    return () => removeEventListener('keydown', echap)
  })

  const etroit = cotes.format === 'etroit'
  const vu = estVu(reseau, reglage)
  const mieux = conseil(d, reglage, reseau)
  const place = disposition.places[reseau.rang]
  const y = place.y + (dessous(place.crans, cran) ? cotes.bande + cotes.air : 0)
  const largeur = etroit ? cotes.largeur : LARGEUR
  const cote = etroit ? 150 : 176
  const gros = reseau.comptes > 60 ? 3.5 : reseau.comptes > 24 ? 6 : 9
  const enDessin = (px: number) => (px * 100) / cote
  const trace = tracer(reseau)
  const forme = t.fiche.forme(reseau.schema, reseau.tentatives)
  return (
    <section
      ref={fiche} className="fiche" role="dialog" aria-labelledby="titre-fiche" tabIndex={-1}
      style={{ left: cotes.largeur - largeur, top: Math.max(-60, Math.min(disposition.hauteur - (etroit ? HAUTEUR.etroit : HAUTEUR.autre), y - 150)), width: largeur }}
    >
      <button type="button" className="fermer" aria-label={t.fiche.fermer} onClick={onFermer}>
        <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16"><path d="M2 2l12 12M14 2L2 14" /></svg>
      </button>
      <div aria-live="polite">
        <h2 id="titre-fiche">{t.fiche.titre(vu)}</h2>
        <svg aria-hidden="true" viewBox="0 0 100 100" width={cote} height={cote}>
          <path className="trait" d={trace.traits} strokeWidth="1.6" />
          <path className="trait" d={trace.points} strokeWidth={gros} />
          <path className="pointe" d={flecher(reseau, enDessin(POINTE_PX))} />
        </svg>
        <p className="forme">{forme}</p>
        {reseau.suite && <p>{t.fiche.suite}</p>}
        <p>{t.fiche.chiffres(reseau.comptes, reseau.paiements, reseau.montant)}</p>
        {reseau.grosAvant && <p className="morceaux">{t.fiche.grosAvant}</p>}
        {reseau.morceaux > 1 && <p className="morceaux">{t.fiche.morceaux}</p>}
        <p className="conseil">
          {vu ? t.fiche.signale(SCENARIOS.filter((s) => reseau.crans[s] > reglage[s]))
            : mieux ? t.fiche.conseil(mieux.scenario, d.crans[mieux.scenario][mieux.cran], mieux.dossiers) : t.fiche.impossible}
        </p>
      </div>
      <div className="gestes">
        {mieux && (
          <button
            type="button" className="essayer"
            onClick={() => {
              onEssayer(mieux.scenario, mieux.cran)
              fiche.current!.focus()        // le bouton utilisé disparaît
            }}
          >
            {t.fiche.essayer}
          </button>
        )}
        {autre && <button type="button" onClick={onAutre}>{t.fiche.autre}</button>}
      </div>
    </section>
  )
}
