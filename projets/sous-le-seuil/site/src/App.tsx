import { useEffect, useState } from 'react'
import { Attente, Ecran, Entete, useCotes } from './Cadre.tsx'
import { json } from './json.ts'
import { type Donnees, type Fichier, lire } from './moteur/index.ts'
import { Regler } from './Regler.tsx'

export function App() {
  const cotes = useCotes()
  const [donnees, setDonnees] = useState<Donnees | null>(null)
  const [erreur, setErreur] = useState(false)
  useEffect(() => {
    (window.reglages ?? json<Fichier>('reglages')).then((f) => setDonnees(lire(f))).catch(() => setErreur(true))
  }, [])
  if (!donnees) return <Attente page="regler" erreur={erreur} />
  return <Ecran cotes={cotes}><Regler d={donnees} cotes={cotes} entete={<Entete page="regler" />} /></Ecran>
}
