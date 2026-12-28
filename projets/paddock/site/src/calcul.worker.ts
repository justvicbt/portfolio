import { type FichierCourse, type Pilote, type Plan, lireCourse, preparerPilote, simuler } from './moteur/index.ts'

export type Demande = { fichier: FichierCourse; code: string } | { cle: string; plan: Plan; normal: boolean }

let pilote: Pilote

self.onmessage = ({ data }: MessageEvent<Demande>) => {
  if ('fichier' in data) {
    pilote = preparerPilote(lireCourse(data.fichier), data.code)
    return
  }
  self.postMessage({ cle: data.cle, resultat: simuler(pilote, data.plan, { normal: data.normal }) })
}
