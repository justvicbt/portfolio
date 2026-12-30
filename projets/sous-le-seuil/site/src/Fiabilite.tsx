import type { CSSProperties, ReactNode } from 'react'
import { t } from './langue.ts'
import type { TextesFiabilite } from './langues/fr-fiabilite.tsx'
import type { Ecart, Mesures, Schema } from './mesures.ts'
import { Liste, Partie } from './Partie.tsx'
import './pages.css'

/** De la ligne au point le plus haut, en pixels. */
const HAUTEUR = 150

export function Fiabilite({ m, f }: { m: Mesures; f: TextesFiabilite }) {
  const { C1, C2, C3, C4 } = m.conditions
  const toutes = Object.values(m.conditions)
  // Une même échelle pour les trois mesures en points.
  const parPoint = HAUTEUR / Math.max(...[C1, C2, C4].map((c) => c.a - c.seuil))
  const parDossier = HAUTEUR / (C3.max - C3.min)
  const hauteurs = (c: Ecart) => ({ points: [(c.mesure - c.seuil) * parPoint], trait: [(c.de - c.seuil) * parPoint, (c.a - c.seuil) * parPoint] as const })
  const { ecart } = f.conditions
  const demontres = m.schemas.filter((s) => s.demontre)
  const gagnes = demontres.filter((s) => s.ecart > 0).length
  return (
    <>
      <section className="jour ouverture">
        <h1>{f.titre(toutes.length, toutes.filter((c) => c.remplie).length)}</h1>
        <p>{f.essai(m.banque)}</p>
        <p><strong>{f.reserve(m.banque)}</strong></p>
      </section>

      <section className="conditions" aria-labelledby="conditions">
        <h2 id="conditions" className="invisible">{f.conditions.titre}</h2>
        <p className="lire">{f.conditions.lire(m.niveau)}</p>
        <ul>
          <Condition
            nom={f.conditions.C1.nom} detail={f.conditions.C1.detail(m.prevu, m.perte)} {...hauteurs(C1)}
            mesure={f.conditions.C1.mesure(C1.mesure)} marge={f.conditions.C1.marge(C1.de, C1.a)}
            seuil={f.conditions.C1.seuil(C1.seuil)} verdict={f.conditions.verdict('C1', C1.remplie)}
          />
          <Condition
            nom={f.conditions.C2.nom} detail={f.conditions.C2.detail} {...hauteurs(C2)}
            mesure={ecart.mesure(C2.mesure)} marge={ecart.marge(C2.de, C2.a)} seuil={ecart.seuil(C2.seuil)} verdict={f.conditions.verdict('C2', C2.remplie)}
          />
          <Condition
            nom={f.conditions.C3.nom} detail={f.conditions.C3.detail(C3.pour)} points={C3.mesures.map((x) => (x - C3.min) * parDossier)}
            mesure={f.conditions.C3.mesure(C3.mesures)} marge={f.conditions.C3.marge} seuil={f.conditions.C3.plancher(C3.min)}
            plafond={f.conditions.C3.plafond(C3.max)} verdict={f.conditions.verdict('C3', C3.remplie)}
          />
          <Condition
            nom={f.conditions.C4.nom} detail={f.conditions.C4.detail} {...hauteurs(C4)}
            mesure={ecart.mesure(C4.mesure)} marge={ecart.marge(C4.de, C4.a)} seuil={ecart.seuil(C4.seuil)} verdict={f.conditions.verdict('C4', C4.remplie)}
          />
        </ul>
      </section>

      <div className="nuit parties">
        <Partie titre={f.attente.titre}><p>{f.attente.texte(toutes.filter((c) => c.attendue).length)}</p></Partie>
        <section className="echange">
          <h2>{f.schemas.titre}</h2>
          <p>{f.schemas.total(m.total, m.completes)}</p>
          <p>{f.schemas.texte(gagnes, demontres.length - gagnes, m.schemas.length - demontres.length)}</p>
          <Schemas schemas={m.schemas} f={f.schemas} />
        </section>
        <Partie titre={f.utiles.titre(Math.round((10 * m.utiles[0][0]) / m.utiles[0][1]))}><p>{f.utiles.texte(m.utiles)}</p><p>{f.utiles.apres}</p></Partie>
        <Partie titre={f.limites.titre}><p>{f.limites.volume(m.banque)}</p><p>{f.limites.portee}</p></Partie>
        <Partie titre={f.etude.titre}>
          <p>{f.etude.question}</p>
          <blockquote>{f.etude.conclusion(m.etude)}</blockquote>
          <p>{f.etude.limite}</p>
        </Partie>
        <Partie titre={f.liens.titre}><Liste de={f.liens.liste} /></Partie>
      </div>
    </>
  )
}

interface PropsCondition {
  nom: string
  detail: string
  mesure: string
  marge: string
  seuil: string
  plafond?: string
  verdict: string
  /** En pixels au-dessus de la ligne. */
  points: number[]
  trait?: readonly [number, number]
}

/** Au-dessus de la ligne, sur le jaune : la mesure. Tout ce que dit le dessin est aussi écrit. */
function Condition({ nom, detail, mesure, marge, seuil, plafond, verdict, points, trait }: PropsCondition) {
  const milieu = points.reduce((a, b) => a + b) / points.length
  return (
    <li>
      <div className="dit"><h3>{nom}</h3><p>{detail}</p></div>
      <div className="releve" style={{ height: HAUTEUR + 34 }}>
        <div aria-hidden="true">
          {trait && <i className="trait" style={{ bottom: trait[0], height: trait[1] - trait[0] }} />}
          {points.map((y, i) => <i key={i} className="point" style={{ bottom: y, left: 18 * i }} />)}
          {plafond && <i className="plafond" style={{ bottom: HAUTEUR }} />}
        </div>
        <p className="mesure" style={{ bottom: milieu, left: 18 * points.length + 12 }}><strong>{mesure}</strong> <span>{marge}</span></p>
      </div>
      <div className="dessous">
        {plafond && <p className="etiquette-seuil" style={{ top: -HAUTEUR - 24 }}>{plafond}</p>}
        <p className="etiquette-seuil">{seuil}</p>
        <p className="verdict">{verdict}</p>
      </div>
    </li>
  )
}

/** À droite de la ligne, sur le jaune : ce que le réglage voit en plus. À gauche, sur l'encre : ce qu'il voit en moins. */
function Schemas({ schemas, f }: { schemas: Schema[]; f: TextesFiabilite['schemas'] }) {
  const [min, max] = [Math.min(...schemas.map((s) => s.de)) - 1, Math.max(...schemas.map((s) => s.a)) + 1]
  const part = (x: number) => (x - min) / (max - min)
  const place = (x: number) => `${(100 * part(x)).toFixed(2)}%`
  const marque = (s: Schema): ReactNode => (
    <>
      <i className="trait" style={{ left: place(s.de), width: `calc(${place(s.a)} - ${place(s.de)})` }} />
      <i className="point" style={{ left: place(s.ecart) }} />
    </>
  )
  return (
    <div className="schemas" style={{ '--zero': part(0) } as CSSProperties}>
      <p className="repere"><span>{f.repere}</span></p>
      <ul>
        {schemas.map((s) => (
          <li key={s.schema}>
            <p className="nom">{t.fiche.forme(s.schema, 1)} <span>{s.schema}</span></p>
            <div className="plan" aria-hidden="true"><div className="moins">{marque(s)}</div><div className="plus">{marque(s)}</div></div>
            <p className="valeur">
              <strong>{f.ecart(s.ecart)}</strong> <span>{f.marge(s.de, s.a)}{!s.demontre && <>, <b>{f.nonDemontre}</b></>}</span>{' '}
              <span className="tentatives">{f.tentatives(s.vues, s.passage, s.tentatives)}</span>
            </p>
          </li>
        ))}
      </ul>
    </div>
  )
}
