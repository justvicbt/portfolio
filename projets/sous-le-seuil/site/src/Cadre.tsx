import { type CSSProperties, type ReactNode, useEffect, useState } from 'react'
import { LANGUES, type Langue, PAGES, type Page } from './adresse.ts'
import { t } from './langue.ts'
import { type Cotes, coter } from './scene.ts'

/** Les cotes suivent la largeur de la page, barre de défilement déduite. */
export function useCotes(): Cotes {
  const [largeur, setLargeur] = useState(() => document.documentElement.clientWidth)
  useEffect(() => {
    // À l'image suivante : changer la page pendant la mesure ferait mesurer deux fois.
    const guetteur = new ResizeObserver(() => requestAnimationFrame(() => setLargeur(document.documentElement.clientWidth)))
    guetteur.observe(document.documentElement)
    return () => guetteur.disconnect()
  }, [])
  return coter(largeur)
}

export function Ecran({ cotes, children }: { cotes: Cotes; children: ReactNode }) {
  return (
    <div className="page" data-format={cotes.format} style={{ '--marge': `${cotes.marge}px`, '--largeur': `${cotes.largeur}px` } as CSSProperties}>
      {children}
    </div>
  )
}

/** page absente : l'adresse n'existe pas. adresses : la même page dans chaque langue, avec le réglage en cours. */
export function Entete({ page, adresses = PAGES[page ?? 'regler'] }: { page?: Page; adresses?: Record<Langue, string> }) {
  const autre = t.langue === 'fr' ? 'en' : 'fr'
  const complete = (langue: Langue) => location.origin + adresses[langue].split('?')[0]
  return (
    <header>
      {/* React les pose dans <head>. Chaque page annonce ses deux versions, elle-même comprise. */}
      {page && LANGUES.map((l) => <link key={l} rel="alternate" hrefLang={l} href={complete(l)} />)}
      {page && <link rel="alternate" hrefLang="x-default" href={complete('fr')} />}
      <div className="titre-site">
        <a href={PAGES.regler[t.langue]} className="marque" lang="fr">{t.cadre.marque}</a>
        <span className="simulee">{t.cadre.simulee}</span>
      </div>
      <nav aria-label={t.cadre.navigation}>
        {(Object.keys(PAGES) as Page[]).map((p) => <a key={p} href={PAGES[p][t.langue]} aria-current={p === page ? 'page' : undefined}>{t.cadre.pages[p]}</a>)}
        <a href={adresses[autre]} hrefLang={autre} lang={autre}>{t.cadre.autreLangue}</a>
      </nav>
    </header>
  )
}

/** children : ce qui ne tient pas dans la scène sur un petit écran. */
export function Pied({ page, children }: { page?: Page; children?: ReactNode }) {
  return (
    <footer className="nuit">
      {children}
      <div className="notes">
        {page !== 'fiabilite' && <p>{t.cadre.test} <a href={PAGES.fiabilite[t.langue]}>{t.cadre.lireLeTest}</a></p>}
        <p className="discret">{t.cadre.donnees} <a href={`${PAGES.methode[t.langue]}#mentions`}>{t.cadre.mentions}</a></p>
      </div>
    </footer>
  )
}

/** Une page de texte : l'en-tête et le début sur le jaune, la suite sur l'encre. */
export function Cadre({ page, titre, children }: { page?: Page; titre: string; children: ReactNode }) {
  const cotes = useCotes()
  useEffect(() => {
    document.title = `${titre}, ${t.cadre.marque}`
    if (location.hash) document.getElementById(location.hash.slice(1))?.scrollIntoView()       // le navigateur cherche l'ancre avant que la page existe
  }, [titre])
  return (
    <Ecran cotes={cotes}>
      <div className="jour"><Entete page={page} /></div>
      <main>{children}</main>
      <Pied page={page} />
    </Ecran>
  )
}

export function Attente({ page, erreur = false }: { page?: Page; erreur?: boolean }) {
  return <Ecran cotes={useCotes()}><div className="jour attente"><Entete page={page} /><main><h1>{erreur ? t.erreur : t.chargement}</h1></main></div></Ecran>
}
