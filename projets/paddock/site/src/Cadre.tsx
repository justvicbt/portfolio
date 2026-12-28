import { type ReactNode, useEffect, useLayoutEffect, useRef, useState } from 'react'

export const DEPOT = 'https://github.com/justvicbt/portfolio'
export const LICENCE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
export const PROJET = `${DEPOT}/tree/main/projets/paddock`
const PAGES = [['/', 'Rejouer'], ['/courses', 'Courses'], ['/fiabilite', 'Fiabilité'], ['/methode', 'Méthode']]

/** Le navigateur cherche l'ancre avant que la page existe : on y va une fois le contenu affiché. */
export function allerALAncre(): void {
  document.getElementById(location.hash.slice(1))?.scrollIntoView()
}

/** En-tête, navigation et pied de page, communs aux quatre pages. outils : la course et le pilote de l'écran Rejouer ; confiance : celle de la course. */
export function Cadre({ page, titre, outils, confiance, children }: { page: string; titre?: string; outils?: ReactNode; confiance?: ReactNode; children: ReactNode }) {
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
  return (
    <>
      <header ref={entete} className={outils ? 'rejeu' : undefined}>
        <div className="entete">
          <span className="marque">Paddock</span>
          {outils}
          <button type="button" className="ouvrir-menu" popoverTarget="menu">Menu</button>
          <div id="menu" popover="auto">
            {confiance}
            <nav aria-label="Pages">
              {PAGES.map(([url, nom]) => <a key={url} href={url} aria-current={url === page ? 'page' : undefined}>{nom}</a>)}
            </nav>
            <Theme />
          </div>
        </div>
      </header>
      <main>{children}</main>
      <footer>
        <p>Un projet de Victor Bessaguet. Les autres sont sur <a href={DEPOT}>mon portfolio GitHub</a>.</p>
        {/* Texte demandé aux sites non officiels : formula1.com/en/toolbar/guidelines.html, partie Internet. Ne pas le traduire. */}
        <p lang="en">
          This website is unofficial and is not associated in any way with the Formula 1 companies. F1, FORMULA ONE, FORMULA 1, FIA FORMULA ONE WORLD
          CHAMPIONSHIP, GRAND PRIX and related marks are trade marks of Formula One Licensing B.V.
        </p>
        <p>Données : <a href="https://openf1.org">OpenF1</a>, <a href={LICENCE}>CC BY-NC-SA 4.0</a>. <a href="/methode#mentions">Mentions</a>.</p>
      </footer>
    </>
  )
}

function Theme() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || 'auto')
  return (
    <label className="theme">
      <span className="invisible">Thème</span>
      <select value={theme} onChange={(e) => {
        const choisi = e.target.value
        setTheme(choisi)
        document.documentElement.dataset.theme = choisi === 'auto' ? '' : choisi
        try {
          localStorage.setItem('theme', choisi === 'auto' ? '' : choisi)
        } catch { /* navigation privée : le choix dure le temps de la visite */ }
      }}>
        <option value="auto">Thème du système</option>
        <option value="clair">Thème clair</option>
        <option value="sombre">Thème sombre</option>
      </select>
    </label>
  )
}
