import { type ReactNode, useEffect } from 'react'
import { Cadre, PROJET, allerALAncre } from './Cadre.tsx'
import { useJson } from './donnees.ts'
import { CENTIEMES, type Condition, type Fiabilite as Mesures, compter, ecart, enPourcent, entre, lire, mesurer, passe } from './mesures.ts'
import { NIVEAUX, type Niveau } from './niveaux.ts'
import { decimal, enLettres, majuscule, pluriel, secondes } from './textes.ts'

/** Aucun chiffre n'est écrit ici : tous viennent de fiabilite.json, et tests/fiabilite.test.tsx le vérifie. */
export default function Fiabilite() {
  const { lu, erreur } = useJson<Mesures>('/fiabilite.json')
  return (
    <Cadre page="/fiabilite" titre="Fiabilité">
      {lu ? <Dossier f={lu} /> : <h1 className="titre-page">{erreur ? "Les mesures n'ont pas pu être lues. Rechargez la page." : 'Chargement des mesures'}</h1>}
    </Cadre>
  )
}

const PARTIES = [
  ['question', "Comment j'ai testé le moteur"], ['verdict', 'Le résultat du test'], ['versions', 'Une première version a échoué'], ['defauts', 'Ce qui marche mal'],
  ['silences', "Ce que je n'ai pas pu vérifier"], ['confirmation', 'Le même test sur une nouvelle saison'],
] as const

function Partie({ id, children }: { id: (typeof PARTIES)[number][0]; children: ReactNode }) {
  return <section id={id} aria-labelledby={`t-${id}`}><h2 id={`t-${id}`}>{PARTIES.find(([x]) => x === id)![1]}</h2>{children}</section>
}

const CHANGEMENTS = [
  "Derrière la voiture de sécurité, une voiture ne se cale plus que sur celles qui sont dans le même tour qu'elle.",
  'La fourchette est plus large dans cette file, et sur les courses où une mesure est incertaine.',
  "Quand une gomme est mal mesurée, son usure est rapprochée de celle des autres courses, d'autant plus que la mesure est mauvaise.",
]

export function Dossier({ f }: { f: Mesures }) {
  useEffect(allerALAncre, [])
  const { regles, validation: v, version_1: v1, confirmation: suite } = f
  const [vues, anciennes] = [v.conditions['2'], v.conditions['1']]
  const [c1, c2, c4] = [lire(vues, 'C1'), lire(vues, 'C2'), lire(vues, 'C4')]
  const [min, max] = regles.couverture
  const saisons = (s: number[]) => s.join(' et ')
  const visee = enPourcent(regles.intervalle)

  const CONDITIONS: Record<Condition['condition'], { nom: string; seuil: string }> = {
    C1: { nom: 'Se tromper de moins de secondes que le repère simple', seuil: "l'écart doit être sous zéro, marge d'erreur comprise" },
    C2: { nom: "Bien estimer sa propre marge d'erreur", seuil: `une fourchette annoncée à ${visee} doit contenir le vrai temps dans ${enPourcent(min)} à ${enPourcent(max)} des cas` },
    C3: { nom: 'Ne pas se tromper de plus de places que le repère simple', seuil: `au plus ${decimal(regles.marge_places)} place de plus, marge d'erreur comprise` },
    C4: { nom: 'Faire mieux que le repère des autres pilotes', seuil: "sinon, le site doit dire que l'apport du modèle n'est pas démontré" },
  }
  const mesure = (prevision: string, unite: string, nom: string) =>
    v.mesures.find((m) => m.horizon === regles.horizon && m.prevision === prevision && m.unite === unite && m.mesure === nom)!
  const REPERES = [['moteur', 'Le moteur'], ['repere2', 'Repère des autres pilotes'], ['repere1', 'Repère simple']].map(([cle, nom]) => ({
    nom, s: mesure(cle, 'secondes', 'erreur absolue médiane').valeur, places: mesure(cle, 'places', 'erreur absolue moyenne').valeur,
  }))
  const pireRepere = Math.max(...REPERES.map((r) => r.s))

  const premier = lire(v1.conditions, 'C2')
  const second = lire(anciennes, 'C2')
  const { dedans, requis } = compter(second, min)

  const situation = (nom: string) => v.situations.find((s) => s.situation === nom)!
  const [vsc, sc] = [situation('dont VSC seule'), situation('dont safety car ou drapeau rouge')]
  const spa = v.courses.find((c) => c.course.startsWith('Spa') && c.annee === Math.min(...v.saisons))!
  const nomSpa = `Spa ${spa.annee}`
  const [tot, tard] = [v.courses.reduce((s, c) => s + c.arrives_plus_tot, 0), v.courses.reduce((s, c) => s + c.arrives_plus_tard, 0)]
  const biais = mesure('moteur', 'secondes', 'biais médian')
  const derniere = Math.max(...f.reglage.saisons)
  const recent = (nom: string) => f.reglage.derniere_saison.find((s) => s.situation === nom)!
  const recents = recent('tous')
  const pires = v.pires_cas
  const incidents = pires.filter((p) => p.type !== 'autre').length

  return (
    <article className="texte dossier">
      <h1 className="titre-page">Peut-on croire le rejeu ?</h1>
      <p>
        J'ai caché au moteur de calcul la suite de {c2.cas} vrais arrêts, puis je lui ai demandé de la prévoir. Il remplit
        les {enLettres(vues.length)} conditions écrites avant le test, dont une de justesse. Cette page montre aussi où il se trompe.
      </p>
      <nav className="sommaire" aria-label="Parties du dossier"><ol>{PARTIES.map(([id, nom]) => <li key={id}><a href={`#${id}`}>{nom}</a></li>)}</ol></nav>

      <div id="confiance" className="definitions">
        <p>Cette page juge le moteur en général. Chaque course a en plus son propre niveau de confiance :</p>
        <dl className="niveaux">
          {(Object.keys(NIVEAUX) as Niveau[]).map((n) => <div key={n}><dt><span aria-hidden="true">{NIVEAUX[n].forme}</span> {majuscule(n)} :</dt><dd>{NIVEAUX[n].sens}</dd></div>)}
        </dl>
      </div>

      <Partie id="question">
        <p className="cle">Un pilote vient de changer de pneus. Où sera-t-il {regles.horizon} tours plus tard ?</p>
        <p>
          C'est la question que je pose au moteur, sur de vrais arrêts. Je lui cache tout ce que le pilote a fait ensuite, sauf ses pneus, puis je
          compare sa réponse à ce qui s'est vraiment passé. J'ai écrit les conditions de réussite avant le premier calcul, et je n'ai lancé le test
          qu'une fois.
        </p>
        <p>Pour savoir si le moteur apporte quelque chose, je le compare à deux calculs que tout le monde peut faire :</p>
        <ul>
          <li>dans le <strong>repère simple</strong>, le pilote garde son rythme et perd le temps d'un arrêt ordinaire ;</li>
          <li>le <strong>repère des autres pilotes</strong> fait le même calcul, et ajoute le temps que les autres ont gagné après leur propre arrêt.</li>
        </ul>
        <h3>Les {enLettres(vues.length)} conditions</h3>
        <ol className="conditions">
          {vues.map(({ condition: c }) => <li key={c}><strong>{CONDITIONS[c].nom}.</strong> {majuscule(CONDITIONS[c].seuil)}.</li>)}
        </ol>
      </Partie>

      <Partie id="verdict">
        <p className="cle">Je visais {visee}, j'ai mesuré {enPourcent(c2.valeur)}.</p>
        <p>
          Pour chaque arrêt, le moteur donne une fourchette, c'est-à-dire deux heures de passage entre lesquelles le pilote doit se trouver
          dans {visee} des cas. Il s'y trouvait dans {enPourcent(c2.valeur)} des cas. C'est dans la zone acceptée, {entre(min, max)}, mais près du
          bord, et la marge d'erreur de cette mesure va {entre(c2.bas_95, c2.haut_95)}.
        </p>
        <Couvertures regles={regles} lignes={[{ nom: 'Tous les arrêts', cas: c2.cas, valeur: c2.valeur, bas: c2.bas_95, haut: c2.haut_95 }]} />
        <Conditions titre={`Les ${enLettres(vues.length)} conditions, sur ${saisons(v.saisons)}`} lignes={vues} noms={CONDITIONS} />
        <p className="legende">
          Un écart négatif veut dire que le moteur se trompe moins que le repère. La marge d'erreur dit où tomberait la mesure, dans presque tous les cas,
          si l'on refaisait le test avec d'autres courses.
        </p>
        <h3>Face aux deux repères</h3>
        <table className="reperes-compares">
          <caption>De combien chacun se trompe, {regles.horizon} tours après l'arrêt</caption>
          <thead><tr><th scope="col">Calcul</th><td className="large" /><th scope="col" className="chiffre">Erreur sur le temps<small>la moitié des cas fait mieux</small></th><th scope="col" className="chiffre">Erreur sur la place<small>en moyenne</small></th></tr></thead>
          <tbody>
            {REPERES.map((r) => (
              <tr key={r.nom}>
                <th scope="row">{r.nom}</th>
                <td className="large" aria-hidden="true"><span className="barre-erreur" style={{ width: enPourcent(r.s / pireRepere).replace(/\s/g, '').replace(',', '.') }} /></td>
                <td className="chiffre">{secondes(r.s)}</td>
                <td className="chiffre">{decimal(r.places)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p>
          Face au repère simple, l'avantage est net, avec {secondes(-c1.valeur)} d'erreur en moins en moyenne. Face au repère des autres pilotes, il se
          vérifie aussi, mais il n'est que de {secondes(-c4.valeur)}.
        </p>
      </Partie>

      <Partie id="versions">
        <p>
          Le premier test portait sur {premier.cas} arrêts de {saisons(v1.saisons)}. La fourchette annoncée à {visee} ne contenait le vrai temps que
          dans {enPourcent(premier.valeur)} des cas, alors qu'il en fallait au moins {enPourcent(min)}. Cette version était trop sûre d'elle, et <strong>elle a échoué</strong>.
        </p>
        <h3>Ce qui a changé ensuite</h3>
        <ul>{CHANGEMENTS.map((t) => <li key={t}>{t}</li>)}</ul>
        <p>
          Comme ces courses avaient servi à corriger le moteur, elles ne pouvaient plus servir à le juger. J'ai donc
          pris {saisons(v.saisons)}, que je n'avais jamais regardées, et j'ai testé les deux versions sur les mêmes arrêts.
        </p>
        <div className="defile">
          <table>
            <caption>Les deux versions, sur {saisons(v.saisons)}</caption>
            <thead><tr><th scope="col">Condition</th><th scope="col" className="chiffre">Première version</th><th scope="col" className="chiffre">Version du site</th></tr></thead>
            <tbody>
              {vues.map((c) => {
                const avant = lire(anciennes, c.condition)
                return (
                  <tr key={c.condition}>
                    <th scope="row">{CONDITIONS[c.condition].nom}</th>
                    {[avant, c].map((x, i) => <td key={i} className="chiffre">{mesurer(x, x.valeur)}<small>{passe(x) ? 'remplie' : <strong>non remplie</strong>}</small></td>)}
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
        <p>
          L'ancienne version échoue encore, de très peu, avec {dedans} arrêts dans la fourchette alors qu'il en fallait {requis}. La règle était fixée
          d'avance, donc je ne l'arrondis pas.
        </p>
        <p>
          La nouvelle ne prévoit pas mieux le temps, puisque son erreur ne change que
          de {ecart(v.choix.v2_moins_v1_s, CENTIEMES)} s, avec une marge de {ecart(v.choix.bas_95, CENTIEMES)} à {ecart(v.choix.haut_95, CENTIEMES)} s. Par contre, elle estime mieux sa propre marge d'erreur, et c'est pour cela que je l'ai choisie.
        </p>
      </Partie>

      <Partie id="defauts">
        <Couvertures regles={regles} lignes={[
          ...(['sans neutralisation', 'dont safety car ou drapeau rouge', 'dont VSC seule'] as const).map((s, i) => {
            const x = situation(s)
            return { nom: ['Course normale', 'Safety car ou drapeau rouge', 'Voiture de sécurité virtuelle (VSC)'][i], cas: x.cas, valeur: x.couverture, bas: x.bas_95, haut: x.haut_95 }
          }),
          { nom: nomSpa, cas: spa.cas, valeur: spa.couverture, bas: null, haut: null },
        ]} />
        <h3>{nomSpa}</h3>
        <p>
          Le vrai temps n'est dans la fourchette que pour {Math.round(spa.couverture * spa.cas)} arrêts sur {spa.cas}, et une averse ne l'explique qu'en
          partie. J'ai gardé cette course parce que je l'avais décidé avant le test. Sans elle, la mesure d'ensemble serait
          de {enPourcent(lire(v.sans_spa_2023, 'C2').valeur)} au lieu de {enPourcent(c2.valeur)}.
        </p>
        <h3>Les voitures de sécurité virtuelles (VSC)</h3>
        <p>
          Sous VSC, tout le monde ralentit, mais pas pendant la même durée. Le moteur ne tombe juste que dans {enPourcent(vsc.couverture)} des cas, et je
          n'ai que {vsc.cas} arrêts pour le mesurer. Ce défaut vient du test, qui cache au moteur le temps du pilote. Le site, lui, connaît ce temps.
        </p>
        <h3>Des gains un peu sous-estimés</h3>
        <p>
          Quand le vrai temps sort de la fourchette, le pilote est arrivé plus tôt que prévu {tot} fois et plus tard {tard} fois. L'écart typique est
          de {secondes(biais.valeur)}, avec une marge de {decimal(biais.bas_95)} à {secondes(biais.haut_95)}. Un arrêt rapporte donc un peu plus que ce que dit le site. Je ne l'ai pas corrigé, parce que changer
          le moteur après avoir vu le résultat fausserait le test.
        </p>
        <h3>Les {enLettres(pires.length)} pires cas</h3>
        <p>
          {pires.every((p) => p.erreur_s < 0) && 'Ils vont tous dans le même sens, avec un pilote qui arrive bien plus tard que prévu. '}
          {majuscule(enLettres(incidents))} sur {enLettres(pires.length)} viennent d'un arrêt raté, d'un accrochage ou d'une pénalité, que personne ne peut prévoir.
        </p>
        <div className="defile">
          <table className="pires empile">
            <caption className="invisible">Les {enLettres(pires.length)} plus grosses erreurs</caption>
            <thead><tr><th scope="col">Arrêt</th><th scope="col" className="chiffre">Retard sur la prévision</th><th scope="col">Ce qui s'est passé</th></tr></thead>
            <tbody>
              {pires.map((p) => (
                <tr key={`${p.course} ${p.annee} ${p.nom} ${p.tour_entree}`}>
                  <th scope="row">{p.nom}<small>{p.course} {p.annee}, tour {p.tour_entree}</small></th>
                  <td className="chiffre">{secondes(-p.erreur_s)}</td>
                  <td>{p.cause}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Partie>

      <Partie id="silences">
        <ul>
          <li>
            <strong>Ce que vaut le moteur pour les voitures de {derniere}.</strong> Le règlement a changé, et le test porte sur les voitures d'avant.
            Sur les {pluriel(recents.cas, 'arrêt')} de {derniere}, la fourchette ne contient le vrai temps que dans {enPourcent(recents.couverture)} des cas, avec une marge
            d'erreur {entre(recents.bas_95, recents.haut_95)}. C'est {enPourcent(recent('sans neutralisation').couverture)} quand rien ne neutralise la course après
            l'arrêt, et {enPourcent(recent('avec neutralisation').couverture)} dans le cas contraire. Comme ces courses ont servi à régler le moteur, ce n'est pas
            une validation. La <a href="#confirmation">confirmation</a> viendra des prochaines courses.
          </li>
          <li><strong>Ce qu'auraient fait les rivaux.</strong> Ils gardent leur vraie course, alors qu'un rival menacé se serait peut-être arrêté plus tôt.</li>
          <li><strong>La place à l'arrivée.</strong> Le test se termine {regles.horizon} tours après l'arrêt aux stands, et je n'ai rien mesuré plus loin.</li>
          <li><strong>La justesse de chaque pourcentage.</strong> J'ai vérifié la place prévue, celle du milieu des simulations. Je n'ai pas vérifié qu'un résultat annoncé à {enPourcent(min)} arrive vraiment aussi souvent.</li>
          <li><strong>La réponse après une voiture de sécurité.</strong> Elle est bonne dans le test, mais sur {pluriel(sc.cas, 'arrêt')} seulement.</li>
        </ul>
        <p>
          <a href={`${PROJET}/docs/rejeu/protocole_v2.md`}>Le protocole écrit avant le test</a> et <a href={`${PROJET}/docs/rejeu/results/v2_validation_cas.csv`}>les
          résultats, arrêt par arrêt</a>, sont publics.
        </p>
      </Partie>

      <Partie id="confirmation">
        <p>
          Je refais le même test sur les courses de {suite.saison}, avec le moteur tel qu'il est et sans aucun réglage pendant la saison. Je
          donnerai le verdict une seule fois, à {suite.cas_minimum} arrêts. <a href={`${PROJET}/docs/rejeu/protocole_${suite.saison}.md`}>Le protocole</a> est écrit d'avance.
        </p>
        {suite.cas === 0 ? <p className="cle">Aucune course de {suite.saison} pour l'instant.</p> : (
          <>
            <p className="cle">{pluriel(suite.cas, 'arrêt')} sur {suite.cas_minimum}, dans {pluriel(suite.courses, 'course')}.{!suite.verdict.length && ' Pas encore de verdict.'}</p>
            {!suite.cumul.length && <p>Je publierai les chiffres à partir de {suite.courses_minimum} courses. Avant, leur marge d'erreur ne voudrait rien dire.</p>}
          </>
        )}
        {suite.cumul.length > 0 && <Conditions titre="Chiffres cumulés, sans verdict" lignes={suite.cumul} noms={CONDITIONS} />}
        {suite.verdict.length > 0 && <Conditions titre="Le verdict" lignes={suite.verdict} noms={CONDITIONS} />}
      </Partie>
    </article>
  )
}

/** Un tableau des conditions ; sans résultat, ce sont des chiffres cumulés. */
function Conditions({ titre, lignes, noms }: { titre: string; lignes: Condition[]; noms: Record<Condition['condition'], { nom: string }> }) {
  const jugees = lignes[0].resultat !== undefined
  return (
    <div className="defile">
      <table className="empile">
        <caption>{titre}</caption>
        <thead><tr><th scope="col">Condition</th><th scope="col" className="chiffre">Mesuré</th><th scope="col" className="chiffre">Marge d'erreur</th>{jugees && <th scope="col">Résultat</th>}</tr></thead>
        <tbody>
          {lignes.map((c) => (
            <tr key={c.condition}>
              <th scope="row">{noms[c.condition].nom}</th>
              <td className="chiffre">{mesurer(c, c.valeur)}</td>
              <td className="chiffre">{mesurer(c, c.bas_95)} à {mesurer(c, c.haut_95)}</td>
              {jugees && <td>{passe(c) ? 'Remplie' : <strong>Non remplie</strong>}</td>}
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
function Couvertures({ regles, lignes }: { regles: Mesures['regles']; lignes: Ligne[] }) {
  const [min, max] = regles.couverture
  const place = (x: number) => ({ '--x': x }) as React.CSSProperties
  return (
    <figure className="couvertures">
      <figcaption>Part des vrais temps qui tombent dans la fourchette annoncée à {enPourcent(regles.intervalle)}. La zone grise est la zone acceptée, {entre(min, max)}. Le trait fin est la marge d'erreur, quand elle est connue.</figcaption>
      <ul>
        {lignes.map((l) => (
          <li key={l.nom}>
            <span>{l.nom}<small>{pluriel(l.cas, 'arrêt')}</small></span>
            <span className="axe-couverture" aria-hidden="true">
              <i className="zone-acceptee" style={{ '--x': min, '--y': max } as React.CSSProperties} />
              {l.bas !== null && <i className="marge" style={{ '--x': l.bas, '--y': l.haut } as React.CSSProperties} />}
              <i className="point" style={place(l.valeur)} />
            </span>
            <strong className="chiffre">{enPourcent(l.valeur)}</strong>
          </li>
        ))}
      </ul>
    </figure>
  )
}
