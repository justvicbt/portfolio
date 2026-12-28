import { useEffect, useRef, useState } from 'react'
import type { Demande } from './calcul.worker.ts'
import type { FichierCourse, Plan, Resultat } from './moteur/index.ts'

interface Reponse {
  cle: string
  resultat: Resultat
}

/**
 * Les simulations d'un pilote, hors du fil de l'écran. Pendant un geste, seule la dernière demande attend son tour, et le
 * dernier résultat reste affiché. scenario null : rien à calculer.
 */
export function useCalcul(fichier: FichierCourse, code: string, scenario: { plan: Plan; normal: boolean } | null) {
  const [reponse, setReponse] = useState<Reponse | null>(null)
  const [erreur, setErreur] = useState(false)
  const poste = useRef<{ demander: (d: Demande) => void }>(null)
  const actif = scenario !== null

  useEffect(() => {
    if (!actif) return
    const worker = new Worker(new URL('./calcul.worker.ts', import.meta.url), { type: 'module' })
    let occupe = false
    let suivante: Demande | null = null
    const demander = (d: Demande) => {
      if (occupe) suivante = d
      else worker.postMessage(d)
      occupe = true
    }
    worker.onmessage = ({ data }: MessageEvent<Reponse>) => {
      setReponse(data)
      occupe = false
      if (suivante) demander(suivante)
      suivante = null
    }
    worker.onerror = () => setErreur(true)
    worker.postMessage({ fichier, code })
    poste.current = { demander }
    return () => {
      worker.terminate()
      setReponse(null)
    }
  }, [fichier, code, actif])

  const cle = scenario && JSON.stringify(scenario)
  useEffect(() => {
    if (cle) poste.current?.demander({ cle, ...JSON.parse(cle) })
  }, [cle])
  return { resultat: scenario && reponse ? reponse.resultat : null, enCours: scenario !== null && reponse?.cle !== cle, erreur }
}
