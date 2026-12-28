import { type CSSProperties, useEffect, useMemo, useState } from 'react'
import { type Adresse, ecrireAdresse, ecrirePlan, lireAdresse } from './adresse.ts'
import { useCalcul } from './calcul.ts'
import { ChoixCourse, ChoixPilote, type Index } from './Choix.tsx'
import { Circuit } from './Circuit.tsx'
import { Ecart } from './Ecart.tsx'
import {
  type Course, type FichierCourse, type Pilote, type Plan, arrets, lireCourse, preparerPilote, refus, resteReel, suivreRates,
} from './moteur/index.ts'
import { heures, passages } from './piste.ts'
import { deplacer, dessinable, retirer } from './plan.ts'
import { Reglages } from './Reglages.tsx'
import { Relais, neutralisations } from './Relais.tsx'
import { PanneauReel, PanneauResultat } from './Resultat.tsx'
import { ETATS, de, famille, phrase, rang, sansCodes, secondes, tours as enTours } from './textes.ts'

/** Adresse et état de l'écran, toujours d'accord. Un nouveau pilote ou une nouvelle course s'ajoute à l'historique. */
function useAdresse(): [Adresse, (a: Partial<Adresse>) => void] {
  const [adresse, setAdresse] = useState(() => lireAdresse(new URL(location.href)))
  useEffect(() => {
    const revenir = () => setAdresse(lireAdresse(new URL(location.href)))
    addEventListener('popstate', revenir)
    return () => removeEventListener('popstate', revenir)
  }, [])
  useEffect(() => {                  // Safari refuse plus de 100 changements d'adresse en 30 s : on attend la fin du geste
    const id = setTimeout(() => history.replaceState(null, '', ecrireAdresse(adresse)), 250)
    return () => clearTimeout(id)
  }, [adresse])
  const changer = (a: Partial<Adresse>) => {
    const suivante = { ...adresse, ...a }
    if (a.course || a.pilote) {
      history.replaceState(null, '', ecrireAdresse(adresse))
      history.pushState(null, '', ecrireAdresse(suivante))
    }
    setAdresse(suivante)
  }
  return [adresse, changer]
}

function useJson<V>(url: string): { lu: V | null; erreur: boolean } {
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

export function App() {
  const [adresse, changer] = useAdresse()
  const { lu: index } = useJson<Index>('/courses/index.json')
  const { lu: fichier, erreur } = useJson<FichierCourse>(`/courses/${adresse.course}.json`)
  const code = fichier && (fichier.pilotes.find((p) => p.code === adresse.pilote) ?? fichier.pilotes.find((p) => p.modifiable) ?? fichier.pilotes[0]).code
  return (
    <>
      <header>
        <span className="marque">Paddock</span>
        <ChoixCourse index={index} valeur={adresse.course} onChange={(course) => changer({ course, pilote: null, plan: null, normal: false })} />
        {fichier && <ChoixPilote fichier={fichier} code={code!} onChange={(pilote) => changer({ pilote, plan: null, normal: false })} />}
        {fichier && (
          <p className="confiance">
            Confiance : <strong>{fichier.confiance.niveau}</strong>{fichier.confiance.raison && `, ${fichier.confiance.raison}`}
          </p>
        )}
        <Theme />
      </header>
      <main>
        {erreur && <h1>Cette course n'est pas disponible. Choisissez-en une autre dans la liste.</h1>}
        {!fichier && !erreur && <h1 className="attente">Lecture de la course</h1>}
        {fichier && <Rejeu key={`${adresse.course} ${code}`} fichier={fichier} code={code!} adresse={adresse} onChange={changer} />}
      </main>
      <footer>
        <p>
          Chaque plan est simulé 1 000 fois : l'usure des pneus, la durée des arrêts et les dépassements sont tirés au hasard autour de ce qui a été
          mesuré ce jour-là. Les autres pilotes gardent leur vraie course.
        </p>
        <p>Site non officiel, sans lien avec la Formule 1, sa fédération ni les écuries. Données : OpenF1.</p>
      </footer>
    </>
  )
}

function Theme() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || 'auto')
  return (
    <label className="theme">
      <span className="invisible">Thème</span>
      <select value={theme} onChange={(e) => {
        const choisi = e.target.value
        setTheme(choisi)
        document.documentElement.dataset.theme = choisi === 'auto' ? '' : choisi
        try {
          localStorage.setItem('theme', choisi === 'auto' ? '' : choisi)
        } catch { /* navigation privée : le choix dure le temps de la visite */ }
      }}>
        <option value="auto">Thème du système</option>
        <option value="clair">Thème clair</option>
        <option value="sombre">Thème sombre</option>
      </select>
    </label>
  )
}

interface PropsRejeu {
  fichier: FichierCourse
  code: string
  adresse: Adresse
  onChange: (a: Partial<Adresse>) => void
}

function Rejeu({ fichier, code, adresse, onChange }: PropsRejeu) {
  const { tours } = fichier.course
  const fiche = fichier.pilotes.find((p) => p.code === code)!
  const nom = famille(fiche.nom, code)
  const course = useMemo(() => (fichier.modele ? lireCourse(fichier) : null), [fichier])
  const pilote = useMemo(() => (course && fiche.modifiable ? preparerPilote(course, code) : null), [course, fiche, code])
  const T = useMemo(() => heures(fiche), [fiche])
  const premier = Math.max(T.findIndex((t) => Number.isFinite(t)), 0)
  const vraisArrets = useMemo(() => (pilote ? arrets(pilote.plan) : [...passages(fiche)]), [pilote, fiche])
  // Deux tours après le premier arrêt : il est reparti, et les voitures ne sont pas toutes aux stands comme sous drapeau rouge.
  const [tour, setTour] = useState(() => {
    const depart = (vraisArrets.find((n) => fiche.etat_piste[n - 1] !== 'R') ?? T.length >> 1) + 2
    return Math.max(Math.min(depart, T.length - 1), premier)
  })
  const [rivalChoisi, setRival] = useState<string | null>(null)
  const rival = rivalChoisi ?? plusProche(fichier, course, code)

  const plan = pilote && (adresse.plan && dessinable(adresse.plan, pilote.fin) ? adresse.plan : pilote.plan)
  const raison = plan && refus(course!, plan)
  const normal = adresse.normal && !!pilote?.rates.size
  const modifie = !!pilote && (normal || ecrirePlan(plan!) !== ecrirePlan(pilote.plan))
  const { resultat, enCours, erreur } = useCalcul(fichier, code, modifie && !raison ? { plan: plan!, normal } : null)
  const choisir = (p: Plan) => onChange({ plan: ecrirePlan(p) === ecrirePlan(pilote!.plan) ? null : p })
  const supprimer = (i: number) => {
    choisir(retirer(plan!, i))
    document.getElementById('ajouter')?.focus()        // la poignée ou le bouton utilisé disparaît avec l'arrêt
  }
  useEffect(() => {
    document.title = `${nom}, ${fichier.course.nom} ${fichier.course.saison} : rejouer la course`
  }, [nom, fichier])

  const reelle = fiche.ecart_classement?.calculee ?? fiche.place
  const double = useMemo(() => resultat && { T: resultat.milieu, arrets: new Set(arrets(plan!)) }, [resultat])
  const situation = fiche.place ? `Vraie course : ${rang(fiche.place)}${tours >= T.length ? `, avec ${enTours(tours - T.length + 1)} de retard` : ''}.` : `Vraie course : ${fiche.raison ?? 'non classé'}.`
  return (
    <>
      <div className="reponse">
        <h1 aria-live="polite">
          {!pilote ? `La course ${de(nom)} se consulte, mais ne se modifie pas.`
            : raison ? "Ce plan n'est pas possible."
              : erreur ? 'Le calcul a échoué. Rechargez la page.'
                : resultat ? phrase(nom, resultat, reelle!)
                  : modifie ? 'Calcul en cours' : `Déplacez ${pilote.plan.length > 2 ? 'un' : "l'"}${pilote.plan.length > 2 ? ' ' : ''}arrêt ${de(nom)}.`}
        </h1>
        <p>{pilote ? situation : `${majuscule(fiche.modifiable || fiche.raison ? fiche.raison! : `course non rejouable : ${fichier.confiance.raison}`)}. ${fiche.place ? situation : ''}`}</p>
      </div>
      <div className="travail" style={{ '--tours': tours } as CSSProperties}>
        <Relais fiche={fiche} tours={tours} vraisArrets={vraisArrets} plan={plan} refuse={!!raison} onDeplacer={(i, t) => choisir(deplacer(plan!, i, t, pilote!.fin))}
          onRetirer={supprimer}>
          <Avis pilote={pilote} plan={plan} raison={raison} normal={normal} purges={resultat?.purges ?? null} fiche={fiche} pilotes={fichier.pilotes}
            onNormal={(n) => onChange({ normal: n })} />
          {pilote && <Reglages course={course!} pilote={pilote} plan={plan!} modifie={modifie} onPlan={choisir} onRetirer={supprimer}
            onReinitialiser={() => onChange({ plan: null, normal: false })} />}
          <Legende etat={fiche.etat_piste} />
        </Relais>
        <div className="cote">
          {resultat ? <PanneauResultat r={resultat} reelle={reelle!} enCours={enCours} /> : (
            <PanneauReel place={fiche.place} retard={tours - T.length + 1} arrets={vraisArrets} modifiable={!!pilote && !raison}
              ecart={course && fiche.place ? ecartAuPremier(course, code) : null} />
          )}
          <Circuit fichier={fichier} code={code} rival={rival} double={double} tour={tour} premier={premier} onTour={setTour} />
        </div>
        {rival && T.length > 1 && <Ecart fichier={fichier} code={code} rival={rival} r={resultat} tour={tour} onRival={setRival} onTour={(t) => setTour(Math.max(t, premier))} />}
      </div>
    </>
  )
}

const majuscule = (t: string) => t[0].toUpperCase() + t.slice(1)

/** Temps final d'un pilote, pénalités non purgées comprises. */
const final = (c: Course, j: number, n: number) => c.T[n][j] + resteReel(c, j)

function ecartAuPremier(c: Course, code: string): number | null {
  const n = c.tours
  const temps = c.pilotes.map((p, j) => (p.classe ? final(c, j, n) : NaN)).filter(Number.isFinite)
  const sien = final(c, c.pilotes.findIndex((p) => p.code === code), n)
  return Number.isFinite(sien) ? sien - Math.min(...temps) : null
}

/** Le pilote qui finit le plus près de lui, au même nombre de tours si possible. */
function plusProche(f: FichierCourse, c: Course | null, code: string): string | null {
  const lui = f.pilotes.find((p) => p.code === code)!
  const n = lui.passages.length
  const fin = (p: (typeof f.pilotes)[number]) => (p.passages[n - 1] ?? NaN) + (c ? resteReel(c, c.pilotes.findIndex((q) => q.code === p.code)) : 0)
  const autres = f.pilotes.filter((p) => p !== lui && p.classe && Number.isFinite(fin(p)))
  const memes = autres.filter((p) => p.passages.length === n)
  const [premier] = (memes.length ? memes : autres).sort((a, b) => Math.abs(fin(a) - fin(lui)) - Math.abs(fin(b) - fin(lui)))
  return premier?.code ?? null
}

interface PropsAvis {
  pilote: Pilote | null
  plan: Plan | null
  raison: string | null
  normal: boolean
  purges: (number | null)[] | null
  fiche: FichierCourse['pilotes'][number]
  pilotes: FichierCourse['pilotes']
  onNormal: (normal: boolean) => void
}

/** Tout ce qu'il faut savoir du plan affiché, à côté des bandes. */
function Avis({ pilote, plan, raison, normal, purges, fiche, pilotes, onNormal }: PropsAvis) {
  const { ecart_classement: ecart } = fiche
  const rates = pilote && plan ? suivreRates(pilote, plan, normal) : null
  const purge = (tour: number | null) => (tour === null ? "ajoutée au temps d'arrivée" : `purgée à l'arrêt du tour ${tour}`)
  return (
    <div className="avis">
      <p className="refus" role="status">{raison && `Plan refusé : ${raison}.`}</p>
      {pilote && [...pilote.rates].map(([tour, s]) => (
        <p key={tour}>
          {rates!.disparus.has(tour)
            ? `L'arrêt raté du tour ${tour} est supprimé : ses ${secondes(s)} perdues disparaissent avec lui.`
            : `Arrêt raté au tour ${tour} : ${secondes(s)} de plus qu'un arrêt normal${normal ? ', retirées ici.' : '. Ce temps perdu suit l\'arrêt.'}`}
        </p>
      ))}
      {!!pilote?.rates.size && (
        <label className="case"><input type="checkbox" checked={normal} onChange={(e) => onNormal(e.target.checked)} />avec un arrêt normal</label>
      )}
      {pilote?.penalites.map(([heure, secondes], i) => (
        <p key={heure}>
          Pénalité de {secondes} s : {purge(pilote.purgesReelles[i])} dans la vraie course
          {purges && (purges[i] === pilote.purgesReelles[i] ? ', comme dans votre plan' : `, ${purge(purges[i])} dans votre plan`)}.
        </p>
      ))}
      {ecart && (
        <p>
          Classement officiel : {rang(fiche.place!)}. D'après les heures de passage : {rang(ecart.calculee)}
          {ecart.cause && ` (${sansCodes(ecart.cause, pilotes)})`}. Les simulations se comparent à la {rang(ecart.calculee)} place.
        </p>
      )}
    </div>
  )
}

function Legende({ etat }: { etat: string }) {
  const vus = [...new Set(neutralisations(etat).map(([e]) => e))]
  if (!vus.length) return null
  return (
    <dl className="etats">
      {vus.map((e) => <div key={e}><dt><i className={`zone-${e}`} />{ETATS[e].court} ({ETATS[e].nom.toLowerCase()}) :</dt><dd>{ETATS[e].sens}</dd></div>)}
    </dl>
  )
}
