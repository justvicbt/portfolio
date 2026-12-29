import { Cadre } from './Cadre.tsx'
import { t } from './langue.ts'

export default function Introuvable() {
  return (
    <Cadre titre={t.introuvable.onglet}>
      <article className="texte">
        <h1 className="titre-page">{t.introuvable.titre}</h1>
        <p>{t.introuvable.texte}</p>
      </article>
    </Cadre>
  )
}
