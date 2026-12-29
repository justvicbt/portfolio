import { type CSSProperties, type ReactNode, useEffect } from 'react'
import { Cadre, allerALAncre } from './Cadre.tsx'
import { useJson } from './donnees.ts'
import { t } from './langue.ts'
import type { TextesFiabilite } from './langues/fr-fiabilite.tsx'
import { CENTIEMES, type Condition, type Fiabilite as Mesures, cent, compter, ecart, enPourcent, lire, mesurer, passe } from './mesures.ts'
import { NIVEAUX, type Niveau } from './niveaux.ts'
import { decimal, majuscule, secondes } from './textes.ts'

/** Aucun chiffre n'est écrit ici ni dans les textes : tous viennent de fiabilite.json, et tests/fiabilite.test.tsx le vérifie. */
export default function Fiabilite({ d }: { d: TextesFiabilite }) {
  const { lu, erreur } = useJson<Mesures>('/fiabilite.json')
  return (
    <Cadre page="fiabilite" titre={d.onglet}>
      {lu ? <Dossier f={lu} d={d} /> : <h1 className="titre-page">{erreur ? d.erreur : d.chargement}</h1>}
    </Cadre>
  )
}

type Partie = keyof TextesFiabilite['parties']

export function Dossier({ f, d }: { f: Mesures; d: TextesFiabilite }) {
  useEffect(allerALAncre, [])
  const { regles, validation: v, version_1: v1, confirmation: suite } = f
  const [vues, anciennes] = [v.conditions['2'], v.conditions['1']]
  const [c1, c2, c4] = [lire(vues, 'C1'), lire(vues, 'C2'), lire(vues, 'C4')]
  const [min, max] = regles.couverture
  const visee = enPourcent(regles.intervalle)
  const entre = (a: number, b: number) => d.entre(cent(a), cent(b))
  const zone = entre(min, max)
  const saisons = d.et(v.saisons)
  const enLettres = t.enLettres

  const nom = (c: Condition['condition']) => d.conditions[c].nom
  const seuils: Record<Condition['condition'], string> = {
    C1: d.conditions.C1.seuil, C2: d.conditions.C2.seuil(visee, enPourcent(min), enPourcent(max)),
    C3: d.conditions.C3.seuil(decimal(regles.marge_places)), C4: d.conditions.C4.seuil,
  }
  const mesure = (prevision: string, unite: string, laquelle: string) =>
    v.mesures.find((m) => m.horizon === regles.horizon && m.prevision === prevision && m.unite === unite && m.mesure === laquelle)!
  const reperes = [['moteur', d.verdict.moteur], ['repere2', d.verdict.autres], ['repere1', d.verdict.simple]].map(([cle, titre]) => ({
    titre, s: mesure(cle, 'secondes', 'erreur absolue médiane').valeur, places: mesure(cle, 'places', 'erreur absolue moyenne').valeur,
  }))
  const pireRepere = Math.max(...reperes.map((r) => r.s))

  const premier = lire(v1.conditions, 'C2')
  const { dedans, requis } = compter(lire(anciennes, 'C2'), min)

  const situation = (laquelle: string) => v.situations.find((s) => s.situation === laquelle)!
  const [vsc, sc] = [situation('dont VSC seule'), situation('dont safety car ou drapeau rouge')]
  const spa = v.courses.find((c) => c.course.startsWith('Spa') && c.annee === Math.min(...v.saisons))!
  const nomSpa = `Spa ${spa.annee}`
  const [tot, tard] = [v.courses.reduce((s, c) => s + c.arrives_plus_tot, 0), v.courses.reduce((s, c) => s + c.arrives_plus_tard, 0)]
  const biais = mesure('moteur', 'secondes', 'biais médian')
  const derniere = Math.max(...f.reglage.saisons)
  const recent = (laquelle: string) => f.reglage.derniere_saison.find((s) => s.situation === laquelle)!
  const recents = recent('tous')
  const pires = v.pires_cas
  const incidents = pires.filter((p) => p.type !== 'autre').length

  const partie = (id: Partie, contenu: ReactNode) => <section id={id} aria-labelledby={`t-${id}`}><h2 id={`t-${id}`}>{d.parties[id]}</h2>{contenu}</section>
  const conditions = (titre: string, lignes: Condition[]) => <Conditions d={d} titre={titre} lignes={lignes} />
  const couvertures = (lignes: Ligne[]) => <Couvertures titre={d.couvertures(visee, zone)} zone={[min, max]} lignes={lignes} />
  return (
    <article className="texte dossier">
      <h1 className="titre-page">{d.titre}</h1>
      <p>{d.intro(c2.cas, enLettres(vues.length))}</p>
      <nav className="sommaire" aria-label={d.sommaire}><ol>{Object.entries(d.parties).map(([id, titre]) => <li key={id}><a href={`#${id}`}>{titre}</a></li>)}</ol></nav>

      <div id="confiance" className="definitions">
        <p>{d.niveaux}</p>
        <dl className="niveaux">
          {(Object.keys(NIVEAUX) as Niveau[]).map((n) => <div key={n}><dt><span aria-hidden="true">{NIVEAUX[n]}</span> {majuscule(t.niveaux[n].nom)}{t.deuxPoints}</dt><dd>{t.niveaux[n].sens}</dd></div>)}
        </dl>
      </div>

      {partie('question', <>
        <p className="cle">{d.question.cle(regles.horizon)}</p>
        <p>{d.question.methode}</p>
        <p>{d.question.comparer}</p>
        <ul><li>{d.question.reperes.simple}</li><li>{d.question.reperes.autres}</li></ul>
        <h3>{d.question.conditions(enLettres(vues.length))}</h3>
        <ol className="conditions">{vues.map(({ condition: c }) => <li key={c}><strong>{nom(c)}.</strong> {seuils[c]}</li>)}</ol>
      </>)}

      {partie('verdict', <>
        <p className="cle">{d.verdict.cle(visee, enPourcent(c2.valeur))}</p>
        <p>{d.verdict.fourchette(visee, enPourcent(c2.valeur), zone, entre(c2.bas_95, c2.haut_95))}</p>
        {couvertures([{ nom: d.verdict.tous, cas: c2.cas, valeur: c2.valeur, bas: c2.bas_95, haut: c2.haut_95 }])}
        {conditions(d.verdict.conditions(enLettres(vues.length), saisons), vues)}
        <p className="legende">{d.verdict.lire}</p>
        <h3>{d.verdict.reperes}</h3>
        <table className="reperes-compares">
          <caption>{d.verdict.erreurs(regles.horizon)}</caption>
          <thead>
            <tr>
              <th scope="col">{d.verdict.calcul}</th><td className="large" />
              {[d.verdict.temps, d.verdict.place].map((c) => <th key={c.nom} scope="col" className="chiffre">{c.nom}<small>{c.sens}</small></th>)}
            </tr>
          </thead>
          <tbody>
            {reperes.map((r) => (
              <tr key={r.titre}>
                <th scope="row">{r.titre}</th>
                <td className="large" aria-hidden="true"><span className="barre-erreur" style={{ width: `${(r.s / pireRepere) * 100}%` }} /></td>
                <td className="chiffre">{secondes(r.s)}</td>
                <td className="chiffre">{decimal(r.places)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p>{d.verdict.avantage(secondes(-c1.valeur), secondes(-c4.valeur))}</p>
      </>)}

      {partie('versions', <>
        <p>{d.versions.echec(premier.cas, d.et(v1.saisons), visee, enPourcent(premier.valeur), enPourcent(min))}</p>
        <h3>{d.versions.ensuite}</h3>
        <ul>{Object.entries(d.versions.changements).map(([cle, texte]) => <li key={cle}>{texte}</li>)}</ul>
        <p>{d.versions.nouvellesCourses(saisons)}</p>
        <div className="defile">
          <table>
            <caption>{d.versions.tableau(saisons)}</caption>
            <thead><tr><th scope="col">{d.tableau.condition}</th><th scope="col" className="chiffre">{d.versions.premiere}</th><th scope="col" className="chiffre">{d.versions.site}</th></tr></thead>
            <tbody>
              {vues.map((c) => (
                <tr key={c.condition}>
                  <th scope="row">{nom(c.condition)}</th>
                  {[lire(anciennes, c.condition), c].map((x, i) => (
                    <td key={i} className="chiffre">{mesurer(x, x.valeur, d.unitePlace)}<small>{passe(x) ? d.tableau.remplie : <strong>{d.tableau.nonRemplie}</strong>}</small></td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>{d.versions.ancienne(dedans, requis)}</p>
        <p>{d.versions.nouvelle(ecart(v.choix.v2_moins_v1_s, CENTIEMES), ecart(v.choix.bas_95, CENTIEMES), ecart(v.choix.haut_95, CENTIEMES))}</p>
      </>)}

      {partie('defauts', <>
        {couvertures([
          ...([['sans neutralisation', d.defauts.situations.normale], ['dont safety car ou drapeau rouge', d.defauts.situations.sc], ['dont VSC seule', d.defauts.situations.vsc]] as const)
            .map(([laquelle, titre]) => {
              const x = situation(laquelle)
              return { nom: titre, cas: x.cas, valeur: x.couverture, bas: x.bas_95, haut: x.haut_95 }
            }),
          { nom: nomSpa, cas: spa.cas, valeur: spa.couverture, bas: null, haut: null },
        ])}
        <h3>{nomSpa}</h3>
        <p>{d.defauts.spa(Math.round(spa.couverture * spa.cas), spa.cas, enPourcent(lire(v.sans_spa_2023, 'C2').valeur), enPourcent(c2.valeur))}</p>
        <h3>{d.defauts.vscTitre}</h3>
        <p>{d.defauts.vsc(enPourcent(vsc.couverture), vsc.cas)}</p>
        <h3>{d.defauts.gainsTitre}</h3>
        <p>{d.defauts.gains(tot, tard, secondes(biais.valeur), decimal(biais.bas_95), secondes(biais.haut_95))}</p>
        <h3>{d.defauts.pires(enLettres(pires.length))}</h3>
        <p>
          {pires.every((p) => p.erreur_s < 0) && d.defauts.memeSens}
          {d.defauts.incidents(majuscule(enLettres(incidents)), enLettres(pires.length))}
        </p>
        <div className="defile">
          <table className="pires empile">
            <caption className="invisible">{d.defauts.erreurs(enLettres(pires.length))}</caption>
            <thead><tr><th scope="col">{d.defauts.colonnes.arret}</th><th scope="col" className="chiffre">{d.defauts.colonnes.retard}</th><th scope="col">{d.defauts.colonnes.cause}</th></tr></thead>
            <tbody>
              {pires.map((p) => {
                const cause = d.defauts.cause(p.cause)
                return (
                  <tr key={`${p.course} ${p.annee} ${p.nom} ${p.tour_entree}`}>
                    <th scope="row">{p.nom}<small>{d.defauts.ou(t.nomCourse(p.course), p.annee, p.tour_entree)}</small></th>
                    <td className="chiffre">{secondes(-p.erreur_s)}</td>
                    <td lang={cause === null ? 'fr' : undefined}>{cause ?? p.cause}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </>)}

      {partie('silences', <>
        <ul>
          <li>
            {d.silences.voitures(derniere, t.nArrets(recents.cas), enPourcent(recents.couverture), entre(recents.bas_95, recents.haut_95),
              enPourcent(recent('sans neutralisation').couverture), enPourcent(recent('avec neutralisation').couverture))}
          </li>
          <li>{d.silences.rivaux}</li>
          <li>{d.silences.arrivee(regles.horizon)}</li>
          <li>{d.silences.pourcentages(enPourcent(min))}</li>
          <li>{d.silences.sc(t.nArrets(sc.cas))}</li>
        </ul>
        <p>{d.silences.publics}</p>
      </>)}

      {partie('confirmation', <>
        <p>{d.confirmation.principe(suite.saison, suite.cas_minimum)}</p>
        {suite.cas === 0 ? <p className="cle">{d.confirmation.aucune(suite.saison)}</p> : (
          <>
            <p className="cle">{d.confirmation.avancement(t.nArrets(suite.cas), suite.cas_minimum, t.nCourses(suite.courses), suite.verdict.length > 0)}</p>
            {!suite.cumul.length && <p>{d.confirmation.patience(suite.courses_minimum)}</p>}
          </>
        )}
        {suite.cumul.length > 0 && conditions(d.confirmation.cumul, suite.cumul)}
        {suite.verdict.length > 0 && conditions(d.confirmation.verdict, suite.verdict)}
      </>)}
    </article>
  )
}

/** Un tableau des conditions ; sans résultat, ce sont des chiffres cumulés. */
function Conditions({ d, titre, lignes }: { d: TextesFiabilite; titre: string; lignes: Condition[] }) {
  const jugees = lignes[0].resultat !== undefined
  const mots = d.tableau
  const lue = (c: Condition, x: number) => mesurer(c, x, d.unitePlace)
  return (
    <div className="defile">
      <table className="empile">
        <caption>{titre}</caption>
        <thead><tr><th scope="col">{mots.condition}</th><th scope="col" className="chiffre">{mots.mesure}</th><th scope="col" className="chiffre">{mots.marge}</th>{jugees && <th scope="col">{mots.resultat}</th>}</tr></thead>
        <tbody>
          {lignes.map((c) => (
            <tr key={c.condition}>
              <th scope="row">{d.conditions[c.condition].nom}</th>
              <td className="chiffre">{lue(c, c.valeur)}</td>
              <td className="chiffre" data-avant={`${mots.margeCourte} `}>{d.jusqua(lue(c, c.bas_95), lue(c, c.haut_95))}</td>
              {jugees && <td>{passe(c) ? majuscule(mots.remplie) : <strong>{majuscule(mots.nonRemplie)}</strong>}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

interface Ligne {
  nom: string
  cas: number
  valeur: number
  /** null : la marge n'a pas été calculée. */
  bas: number | null
  haut: number | null
}

/** Part des vrais temps dans l'intervalle, face à la zone acceptée. */
function Couvertures({ titre, zone: [min, max], lignes }: { titre: string; zone: [min: number, max: number]; lignes: Ligne[] }) {
  return (
    <figure className="couvertures">
      <figcaption>{titre}</figcaption>
      <ul>
        {lignes.map((l) => (
          <li key={l.nom}>
            <span>{l.nom}<small>{t.nArrets(l.cas)}</small></span>
            <span className="axe-couverture" aria-hidden="true">
              <i className="zone-acceptee" style={{ '--x': min, '--y': max } as CSSProperties} />
              {l.bas !== null && <i className="marge" style={{ '--x': l.bas, '--y': l.haut } as CSSProperties} />}
              <i className="point" style={{ '--x': l.valeur } as CSSProperties} />
            </span>
            <strong className="chiffre">{enPourcent(l.valeur)}</strong>
          </li>
        ))}
      </ul>
    </figure>
  )
}
