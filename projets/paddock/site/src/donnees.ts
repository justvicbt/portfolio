import { useEffect, useState } from 'react'

export interface Index {
  /** Jour de la dernière mise à jour. */
  genere_le: string
  courses: {
    fichier: string
    saison: number
    circuit: string
    nom: string
    date: string
    tours: number
    niveau: 'solide' | 'fragile' | 'indisponible'
    raison: string | null
    modifiables: number
    /** Pourquoi si peu de pilotes sont modifiables, dans une course rejouable. */
    explication: string | null
  }[]
}

export function useJson<V>(url: string): { lu: V | null; erreur: boolean } {
  const [reponse, setReponse] = useState<{ url: string; lu: V | null } | null>(null)
  useEffect(() => {
    let garde = true
    fetch(url).then((r) => (r.ok ? r.json() : null)).catch(() => null).then((lu: V | null) => {
      if (garde) setReponse({ url, lu })
    })
    return () => {
      garde = false
    }
  }, [url])
  const ici = reponse?.url === url
  return { lu: ici ? reponse.lu : null, erreur: ici && !reponse.lu }
}
