import type { Suites, TextesMethode } from './langues/fr-methode.tsx'
import type { Mesures } from './mesures.ts'
import { type Fichier, estVu, lire } from './moteur/index.ts'
import { Liste, Partie } from './Partie.tsx'
import './pages.css'

export function suites(fichier: Fichier): Suites {
  const { reseaux, retenu } = lire(fichier)
  const compter = (suite: boolean) => {
    const lot = reseaux.filter((r) => r.suite === suite)
    return [lot.length, lot.filter((r) => estVu(r, retenu)).length]
  }
  const [[finis, finisVus], [autres, autresVus]] = [compter(false), compter(true)]
  return { finis, finisVus, autres, autresVus, passentEtContinuent: autres - autresVus, passent: reseaux.length - finisVus - autresVus }
}

export function Methode({ m: { donnees }, fichier, x }: { m: Mesures; fichier: Fichier; x: TextesMethode }) {
  return (
    <>
      <section className="jour ouverture">
        <h1>{x.titre}</h1>
        <p>{x.chapeau}</p>
      </section>
      <div className="nuit parties">
        <Partie titre={x.voir.titre}>
          <dl>
            {x.voir.liste(fichier.scenarios.length, fichier.jours, fichier.schemas.length).map(([mot, sens]) => <div key={mot}><dt>{mot}</dt> <dd>{sens}</dd></div>)}
          </dl>
        </Partie>
        <Partie titre={x.donnees.titre}><p>{x.donnees.source(donnees, fichier.origine)}</p><p>{x.donnees.periode(fichier.jours)}</p></Partie>
        <Partie titre={x.angles.titre}>
          <Liste de={{ finis: x.angles.finis(suites(fichier)), isole: x.angles.isole(donnees), exclus: x.angles.exclus(donnees, fichier.jours), plafond: x.angles.plafond, client: x.angles.client }} />
        </Partie>
        <Partie titre={x.pieges.titre}>
          <Liste de={{ queue: x.pieges.queue(donnees), paiement: x.pieges.paiement(donnees), devises: x.pieges.devises(donnees) }} />
        </Partie>
        <Partie titre={x.suite.titre}><Liste de={x.suite.liste} /></Partie>
        <Partie titre={x.mentions.titre} id="mentions"><Liste de={x.mentions.liste(fichier.origine)} /></Partie>
      </div>
    </>
  )
}
