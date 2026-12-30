import type { ReactNode } from 'react'
import { LIRE_LE_TEST } from './adresse.ts'
import { t } from './langue.ts'

export function Entete() {
  return (
    <header>
      <div className="titre-site">
        <a href="/" className="marque">{t.cadre.marque}</a>
        <span className="simulee">{t.cadre.simulee}</span>
      </div>
      <nav aria-label={t.cadre.pages}><a href="/" aria-current="page">{t.cadre.regler}</a></nav>
    </header>
  )
}

/** children : ce qui ne tient pas dans la scène sur un petit écran. */
export function Pied({ children }: { children: ReactNode }) {
  return (
    <footer className="nuit">
      {children}
      <div className="notes">
        <p>{t.cadre.test} <a href={LIRE_LE_TEST}>{t.cadre.lireLeTest}</a></p>
        <p className="discret">{t.cadre.donnees}</p>
      </div>
    </footer>
  )
}
