import { type ReactNode, useEffect, useState } from 'react'

export const DEPOT = 'https://github.com/justvicbt/portfolio'
export const PROJET = `${DEPOT}/tree/main/projets/paddock`
const PAGES = [['/', 'Rejouer'], ['/courses', 'Courses'], ['/fiabilite', 'Fiabilité'], ['/methode', 'Méthode']]

/** En-tête, navigation et pied de page, communs aux quatre pages. outils : la deuxième ligne de l'en-tête. */
export function Cadre({ page, titre, outils, children }: { page: string; titre?: string; outils?: ReactNode; children: ReactNode }) {
  useEffect(() => {
    if (titre) document.title = `${titre}, Paddock`
  }, [titre])
  return (
    <>
      <header>
        <div className="entete">
          <span className="marque">Paddock</span>
          <nav aria-label="Pages">
            {PAGES.map(([url, nom]) => <a key={url} href={url} aria-current={url === page ? 'page' : undefined}>{nom}</a>)}
          </nav>
          <Theme />
        </div>
        {outils && <div className="outils">{outils}</div>}
      </header>
      <main>{children}</main>
      <footer>
        <p>Un projet de Victor Bessaguet. Les autres sont sur <a href={DEPOT}>mon portfolio GitHub</a>.</p>
        <p>Site non officiel, sans lien avec la Formule 1, sa fédération ni les écuries. Données : OpenF1.</p>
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
