import { Cadre } from './Cadre.tsx'
import { type Index, useJson } from './donnees.ts'
import { NIVEAUX, type Niveau } from './niveaux.ts'
import { majuscule, pluriel } from './textes.ts'

const mois = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', timeZone: 'UTC' })
const jour = (date: string) => mois.format(new Date(date)).replace(/^1 /, '1er ')
const complet = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long', timeZone: 'UTC' })
const adresse = (fichier: string) => `/${fichier.slice(0, 4)}/${fichier.slice(5)}`

export default function Courses() {
  const { lu, erreur } = useJson<Index>('/donnees/index.json')
  const saisons = [...new Set(lu?.courses.map((c) => c.saison))].reverse()
  const compte = (n: Niveau) => lu!.courses.filter((c) => c.niveau === n).length
  return (
    <Cadre page="/courses" titre="Courses">
      <h1 className="titre-page">{erreur ? "La liste des courses n'a pas pu être lue. Rechargez la page." : 'Choisissez une course à rejouer'}</h1>
      {lu && (
        <>
          <p>Chaque course s'ajoute le lendemain de l'arrivée. Dernière mise à jour : {complet.format(new Date(lu.genere_le)).replace(/^1 /, '1er ')}.</p>
          <dl className="niveaux">
            {(Object.keys(NIVEAUX) as Niveau[]).map((n) => (
              <div key={n}><dt><span aria-hidden="true">{NIVEAUX[n].forme}</span> {majuscule(n)}, {pluriel(compte(n), 'course')} :</dt><dd>{NIVEAUX[n].sens}</dd></div>
            ))}
          </dl>
          <div className="saisons">
            {saisons.map((s) => (
              <section key={s} aria-labelledby={`saison-${s}`}>
                <h2 id={`saison-${s}`}>Saison {s}</h2>
                <table className="courses">
                  <thead><tr><th scope="col">Date</th><th scope="col">Course</th><th scope="col">Confiance</th><th scope="col" className="chiffre">Pilotes modifiables</th></tr></thead>
                  <tbody>
                    {lu.courses.filter((c) => c.saison === s).map((c) => (
                      <tr key={c.fichier}>
                        <td className="date">{jour(c.date)}</td>
                        <th scope="row"><a href={adresse(c.fichier)}>{c.nom}</a></th>
                        <td className="niveau"><span aria-hidden="true">{NIVEAUX[c.niveau].forme}</span> {c.niveau}{[c.raison, c.explication].map((t) => t && <small key={t}>{majuscule(t)}</small>)}</td>
                        <td className="chiffre">{c.modifiables || 'aucun'}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </section>
            ))}
          </div>
        </>
      )}
    </Cadre>
  )
}
