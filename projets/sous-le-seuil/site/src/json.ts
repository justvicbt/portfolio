import type { Fichier } from './moteur/index.ts'

declare global {
  interface Window {
    /** Demandé par index.html pour le premier écran. */
    reglages?: Promise<Fichier>
  }
}

export const json = <V,>(nom: string): Promise<V> => fetch(`/donnees/${nom}.json`).then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
