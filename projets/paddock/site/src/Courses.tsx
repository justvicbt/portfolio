import { Cadre } from './Cadre.tsx'
import { type Index, useJson } from './donnees.ts'
import { ecrireAdresse } from './adresse.ts'
import { t } from './langue.ts'
import { NIVEAUX, type Niveau } from './niveaux.ts'
import { Raison } from './Raison.tsx'
import { majuscule } from './textes.ts'

export default function Courses() {
  const { lu, erreur } = useJson<Index>('/donnees/index.json')
  const saisons = [...new Set(lu?.courses.map((c) => c.saison))].reverse()
  const { colonnes } = t.courses
  const compte = (n: Niveau) => lu!.courses.filter((c) => c.niveau === n).length
  return (
    <Cadre page="courses" titre={t.cadre.pages.courses}>
      <h1 className="titre-page">{erreur ? t.courses.erreur : t.courses.titre}</h1>
      {lu && (
        <>
          <dl className="niveaux">
            {(Object.keys(NIVEAUX) as Niveau[]).map((n) => (
              <div key={n}><dt><span aria-hidden="true">{NIVEAUX[n]}</span> {majuscule(t.niveaux[n].nom)}, {t.nCourses(compte(n))}{t.deuxPoints}</dt><dd>{t.niveaux[n].sens}</dd></div>
            ))}
          </dl>
          <p className="legende">{t.courses.miseAJour(t.jourComplet(lu.genere_le))}</p>
          <div className="saisons">
            {saisons.map((s) => (
              <section key={s} aria-labelledby={`saison-${s}`}>
                <h2 id={`saison-${s}`}>{t.courses.saison(s)}</h2>
                <table className="courses">
                  <thead><tr><th scope="col">{colonnes.date}</th><th scope="col">{colonnes.course}</th><th scope="col">{colonnes.confiance}</th><th scope="col" className="chiffre">{colonnes.modifiables}</th></tr></thead>
                  <tbody>
                    {lu.courses.filter((c) => c.saison === s).map((c) => (
                      <tr key={c.fichier}>
                        <td className="date">{t.jour(c.date)}</td>
                        <th scope="row"><a href={ecrireAdresse({ course: c.fichier, pilote: null, plan: null, normal: false }, t.langue)}>{t.nomCourse(c.nom)}</a></th>
                        <td className="niveau"><span aria-hidden="true">{NIVEAUX[c.niveau]}</span> {t.niveaux[c.niveau].nom}{[c.raison, c.explication].map((r) => r && <small key={r}><Raison texte={r} phrase /></small>)}</td>
                        <td className="chiffre" data-apres={t.courses.modifiables(c.modifiables)}>{c.modifiables || t.courses.aucun}</td>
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
