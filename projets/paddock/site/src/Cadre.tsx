import { type ReactNode, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { type Langue, PAGES, type Page } from './adresse.ts'
import { t } from './langue.ts'

const LANGUES: Langue[] = ['fr', 'en']

/** Le navigateur cherche l'ancre avant que la page existe : on y va une fois le contenu affiché. */
export function allerALAncre(): void {
  document.getElementById(location.hash.slice(1))?.scrollIntoView()
}

interface Props {
  /** Absente : la page n'existe pas. */
  page?: Page
  /** La même page dans chaque langue, si elle n'est pas dans PAGES : une course, avec son pilote et son plan. */
  adresses?: Record<Langue, string>
  titre?: string
  /** La course et le pilote de l'écran Rejouer. */
  outils?: ReactNode
  confiance?: ReactNode
  children: ReactNode
}

/** En-tête, navigation et pied de page, communs à toutes les pages. */
export function Cadre({ page, adresses = PAGES[page ?? 'rejouer'], titre, outils, confiance, children }: Props) {
  const entete = useRef<HTMLElement>(null)
  useEffect(allerALAncre, [])
  // La scène occupe ce que l'en-tête laisse libre, sur une ligne ou deux.
  useLayoutEffect(() => {
    const guetteur = new ResizeObserver(() => document.documentElement.style.setProperty('--entete', `${entete.current!.offsetHeight}px`))
    guetteur.observe(entete.current!)
    return () => guetteur.disconnect()
  }, [])
  useEffect(() => {
    if (titre) document.title = `${titre}, Paddock`
  }, [titre])
  const autre = t.langue === 'fr' ? 'en' : 'fr'
  const complete = (langue: Langue) => location.origin + adresses[langue].split('?')[0]
  return (
    <>
      {/* React les pose dans <head>. Chaque page annonce ses deux versions, elle-même comprise. */}
      {page && LANGUES.map((l) => <link key={l} rel="alternate" hrefLang={l} href={complete(l)} />)}
      {page && <link rel="alternate" hrefLang="x-default" href={complete('fr')} />}
      <header ref={entete} className={outils ? 'rejeu' : undefined}>
        <div className="entete">
          <span className="marque">Paddock</span>
          {outils}
          <button type="button" className="ouvrir-menu" popoverTarget="menu">{t.cadre.menu}</button>
          <div id="menu" popover="auto">
            {confiance}
            <nav aria-label={t.cadre.navigation}>
              {(Object.keys(PAGES) as Page[]).map((p) => <a key={p} href={PAGES[p][t.langue]} aria-current={p === page ? 'page' : undefined}>{t.cadre.pages[p]}</a>)}
            </nav>
            <a className="langue" href={adresses[autre]} hrefLang={autre} lang={autre}>{t.autreLangue}</a>
            <Theme />
          </div>
        </div>
      </header>
      <main>{children}</main>
      <footer>
        <p>{t.cadre.projet}</p>
        {/* Texte demandé aux sites non officiels : formula1.com/en/toolbar/guidelines.html, partie Internet. Ne pas le traduire. */}
        <p lang="en">
          This website is unofficial and is not associated in any way with the Formula 1 companies. F1, FORMULA ONE, FORMULA 1, FIA FORMULA ONE WORLD
          CHAMPIONSHIP, GRAND PRIX and related marks are trade marks of Formula One Licensing B.V.
        </p>
        <p>{t.cadre.donnees}</p>
      </footer>
    </>
  )
}

function Theme() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || 'auto')
  return (
    <label className="theme">
      <span className="invisible">{t.cadre.theme}</span>
      <select value={theme} onChange={(e) => {
        const choisi = e.target.value
        setTheme(choisi)
        document.documentElement.dataset.theme = choisi === 'auto' ? '' : choisi
        try {
          localStorage.setItem('theme', choisi === 'auto' ? '' : choisi)
        } catch { /* navigation privée : le choix dure le temps de la visite */ }
      }}>
        <option value="auto">{t.cadre.themes.auto}</option>
        <option value="clair">{t.cadre.themes.clair}</option>
        <option value="sombre">{t.cadre.themes.sombre}</option>
      </select>
    </label>
  )
}
