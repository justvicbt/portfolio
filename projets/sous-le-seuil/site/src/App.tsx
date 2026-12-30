import { type CSSProperties, useEffect, useState } from 'react'
import { Entete } from './Cadre.tsx'
import { t } from './langue.ts'
import { type Donnees, type Fichier, lire } from './moteur/index.ts'
import { Regler } from './Regler.tsx'
import { type Cotes, coter } from './scene.ts'

/** Les cotes suivent la largeur de la page, barre de défilement déduite. */
function useCotes(): Cotes {
  const [largeur, setLargeur] = useState(() => document.documentElement.clientWidth)
  useEffect(() => {
    const guetteur = new ResizeObserver(() => setLargeur(document.documentElement.clientWidth))
    guetteur.observe(document.documentElement)
    return () => guetteur.disconnect()
  }, [])
  return coter(largeur)
}

export function App() {
  const cotes = useCotes()
  const [donnees, setDonnees] = useState<Donnees | null>(null)
  const [erreur, setErreur] = useState(false)
  useEffect(() => {
    fetch('/donnees/reglages.json').then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((f: Fichier) => setDonnees(lire(f))).catch(() => setErreur(true))
  }, [])
  const entete = <Entete />
  return (
    <div className="page" data-format={cotes.format} style={{ '--marge': `${cotes.marge}px`, '--largeur': `${cotes.largeur}px` } as CSSProperties}>
      {donnees
        ? <Regler d={donnees} cotes={cotes} entete={entete} />
        : <div className="jour attente">{entete}<main><h1>{erreur ? t.erreur : t.chargement}</h1></main></div>}
    </div>
  )
}
