import { Cadre } from './Cadre.tsx'

export default function Introuvable() {
  return (
    <Cadre page="" titre="Page introuvable">
      <article className="texte">
        <h1 className="titre-page">Cette page n'existe pas</h1>
        <p>L'adresse est peut-être mal écrite. Vous pouvez <a href="/">revenir à l'accueil</a> ou choisir une course dans <a href="/courses">la liste</a>.</p>
      </article>
    </Cadre>
  )
}
