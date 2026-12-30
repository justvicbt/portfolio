import { PAGES } from './adresse.ts'
import { t } from './langue.ts'
import './pages.css'

export const Introuvable = () => (
  <>
    <section className="jour ouverture"><h1>{t.introuvable.titre}</h1></section>
    <section className="nuit introuvable">
      <p className="etiquette-seuil"><a href={PAGES.regler[t.langue]}>{t.introuvable.accueil}</a></p>
      <p>{t.introuvable.texte}</p>
    </section>
  </>
)
