import type { ReactNode } from 'react'
import { Cadre } from './Cadre.tsx'
import { type Index, useJson } from './donnees.ts'
import { t } from './langue.ts'
import type { TextesMethode } from './langues/fr-methode.tsx'
import { TIRAGES } from './moteur/resultat.ts'
import { entier } from './textes.ts'

const Liste = ({ de }: { de: Record<string, ReactNode> }) => <ul>{Object.entries(de).map(([cle, texte]) => <li key={cle}>{texte}</li>)}</ul>

export default function Methode({ m }: { m: TextesMethode }) {
  const { lu } = useJson<Index>('/donnees/index.json')
  return (
    <Cadre page="methode" titre={m.onglet}>
      <article className="texte">
        <h1 className="titre-page">{m.titre}</h1>
        <section>
          <h2>{m.principe.titre}</h2>
          <p>{m.principe.depart}</p>
          <p>{m.principe.avec}</p>
          <Liste de={m.principe.elements} />
          <p>{m.principe.tirages(entier(TIRAGES), entier(TIRAGES * 0.3))}</p>
        </section>
        <section>
          <h2>{m.donnees.titre}</h2>
          <p>
            {m.donnees.source}
            {lu && m.donnees.courses(t.nCourses(lu.courses.length), [...new Set(lu.courses.map((c) => c.saison))], lu.courses.filter((c) => c.modifiables).length)}
          </p>
          <p>{m.donnees.pilotes}</p>
        </section>
        <section>
          <h2>{m.limites.titre}</h2>
          <Liste de={m.limites.liste} />
        </section>
        <section>
          <h2>{m.suite.titre}</h2>
          <Liste de={m.suite.liste} />
        </section>
        <section id="mentions">
          <h2>{m.mentions.titre}</h2>
          <Liste de={m.mentions.liste} />
        </section>
      </article>
    </Cadre>
  )
}
