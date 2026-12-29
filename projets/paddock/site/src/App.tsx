import { type CSSProperties, useEffect, useMemo, useState } from 'react'
import { type Adresse, type Langue, PAGES, ecrireAdresse, ecrirePlan, lireAdresse } from './adresse.ts'
import { useCalcul } from './calcul.ts'
import { Cadre } from './Cadre.tsx'
import { ChoixCourse, ChoixPilote, CourseFermee } from './Choix.tsx'
import { type Index, useJson } from './donnees.ts'
import { Ecart } from './Ecart.tsx'
import { t } from './langue.ts'
import {
  type Course, type FichierCourse, type Pilote, type Plan, arrets, lireCourse, preparerPilote, refus, resteReel, suivreRates,
} from './moteur/index.ts'
import { TIRAGES } from './moteur/resultat.ts'
import { Lecteur, Temps, useLecture } from './lecture.tsx'
import type { Niveau } from './niveaux.ts'
import { heures, passages, suivreEcart, tourDeDepart, trouverCoequipier, voiture } from './piste.ts'
import { deplacer, dessinable, retirer } from './plan.ts'
import { CopierLien, Reglages } from './Reglages.tsx'
import { Relais, neutralisations } from './Relais.tsx'
import { Raison } from './Raison.tsx'
import { Issues, PanneauReel, PanneauResultat, Pourquoi } from './Resultat.tsx'
import { Scene } from './Scene.tsx'
import { entier, famille, phrase, phraseRetard, sansCodes, secondes } from './textes.ts'

/** Adresse et état de l'écran, toujours d'accord. Un nouveau pilote ou une nouvelle course s'ajoute à l'historique. */
function useAdresse(): [Adresse, (a: Partial<Adresse>) => void] {
  const [adresse, setAdresse] = useState(() => lireAdresse(new URL(location.href)))
  useEffect(() => {
    const revenir = () => setAdresse(lireAdresse(new URL(location.href)))
    addEventListener('popstate', revenir)
    return () => removeEventListener('popstate', revenir)
  }, [])
  useEffect(() => {                  // Safari refuse plus de 100 changements d'adresse en 30 s : on attend la fin du geste
    const id = setTimeout(() => history.replaceState(null, '', ecrireAdresse(adresse, t.langue)), 250)
    return () => clearTimeout(id)
  }, [adresse])
  const changer = (a: Partial<Adresse>) => {
    const suivante = { ...adresse, ...a }
    if (a.course || a.pilote) {
      history.replaceState(null, '', ecrireAdresse(adresse, t.langue))
      history.pushState(null, '', ecrireAdresse(suivante, t.langue))
    }
    setAdresse(suivante)
  }
  return [adresse, changer]
}

export function App() {
  const [adresse, changer] = useAdresse()
  const { lu: index } = useJson<Index>('/donnees/index.json')
  const { lu: fichier, erreur } = useJson<FichierCourse>(`/donnees/${adresse.course}.json`)
  const code = fichier && (fichier.pilotes.find((p) => p.code === adresse.pilote) ?? fichier.pilotes.find((p) => p.modifiable) ?? fichier.pilotes[0]).code
  const outils = (
    <>
      <ChoixCourse index={index} valeur={adresse.course} onChange={(course) => changer({ course, pilote: null, plan: null, normal: false })} />
      {fichier && <ChoixPilote fichier={fichier} code={code!} onChange={(pilote) => changer({ pilote, plan: null, normal: false })} />}
    </>
  )
  const confiance = fichier && (
    <a className={fichier.confiance.raison ? 'confiance longue' : 'confiance'} href={`${PAGES.fiabilite[t.langue]}#confiance`}>
      {t.rejouer.confiance}{t.niveaux[fichier.confiance.niveau as Niveau].nom}{fichier.confiance.raison && <>, <Raison texte={fichier.confiance.raison} /></>}
    </a>
  )
  const ici = { ...adresse, pilote: adresse.pilote ?? code ?? null }
  const adresses: Record<Langue, string> = { fr: ecrireAdresse(ici, 'fr'), en: ecrireAdresse(ici, 'en') }
  return (
    <Cadre page="rejouer" adresses={adresses} outils={outils} confiance={confiance}>
      {erreur && (
        <>
          <h1 className="attente">{t.rejouer.absente}</h1>
          <p><a href={PAGES.rejouer[t.langue]}>{t.rejouer.accueil}</a></p>
        </>
      )}
      {!fichier && !erreur && <h1 className="attente">{t.rejouer.chargement}</h1>}
      {fichier && <Rejeu key={`${adresse.course} ${code}`} fichier={fichier} code={code!} adresse={adresse} onChange={changer} />}
    </Cadre>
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
  // Deux tours après le premier arrêt, quand il est reparti.
  const [tour, setTour] = useState(() => {
    const [sienne, ...autres] = [fiche, ...fichier.pilotes.filter((p) => p !== fiche)].map((p) => voiture(heures(p), passages(p), p.etat_piste))
    return tourDeDepart((vraisArrets.find((n) => fiche.etat_piste[n - 1] !== 'R') ?? T.length >> 1) + 2, premier, sienne, fiche.etat_piste, autres)
  })
  const absence = T.some(Number.isFinite) ? null : t.phrase.sansTour(nom, fiche.raison)
  const [rivalChoisi, setRival] = useState<string | null>(null)
  const rival = rivalChoisi ?? rivalNaturel(fichier, code)

  const plan = pilote && (adresse.plan && dessinable(adresse.plan, pilote.fin) ? adresse.plan : pilote.plan)
  const raison = plan && refus(course!, plan)
  const normal = adresse.normal && !!pilote?.rates.size
  const modifie = !!pilote && (normal || ecrirePlan(plan!) !== ecrirePlan(pilote.plan))
  const { resultat, enCours, erreur } = useCalcul(fichier, code, modifie && !raison ? { plan: plan!, normal } : null)
  const choisir = (p: Plan) => onChange({ plan: ecrirePlan(p) === ecrirePlan(pilote!.plan) ? null : p })
  const supprimer = (i: number) => {
    choisir(retirer(plan!, i))
    document.getElementById('ajouter')?.focus()        // le bouton utilisé disparaît avec l'arrêt
  }
  useEffect(() => {
    document.title = t.rejouer.onglet(nom, `${t.nomCourse(fichier.course.nom)} ${fichier.course.saison}`)
  }, [nom, fichier])

  const lien = <CopierLien adresse={ecrireAdresse({ ...adresse, pilote: code }, t.langue)} />
  const reelle = fiche.ecart_classement?.calculee ?? fiche.place
  const double = useMemo(() => resultat && { T: resultat.milieu, arrets: new Set(arrets(plan!)) }, [resultat])
  const ecart = useMemo(() => double && suivreEcart({ T, arrets: vraisArrets }, { T: double.T, arrets: [...double.arrets] }, fiche.etat_piste), [double])
  const coequipier = trouverCoequipier(fichier, code)
  const legende = [double && t.rejouer.legendeVous(entier(TIRAGES)), coequipier && !absence && t.rejouer.legendeCoequipier(famille(coequipier.nom, coequipier.code))].filter(Boolean).join(' ')
  const horloge = useLecture(T, premier, tour, (t) => setTour(Math.max(t, premier)))
  const situation = (
    <>
      {t.rejouer.vraieCourse}
      {fiche.place ? `${t.rang(fiche.place)}${tours >= T.length ? t.rejouer.enRetard(tours - T.length + 1) : ''}` : fiche.raison ? <Raison texte={fiche.raison} /> : t.rejouer.nonClasse}.
    </>
  )
  return (
    <div className="rejouer" style={{ '--tours': tours } as CSSProperties}>
      <div className="reponse">
        <div>
          <h1 aria-live="polite">
            {!pilote ? t.rejouer.consulter(nom)
              : raison ? t.rejouer.impossible
                : erreur ? t.rejouer.echec
                  : resultat ? phrase(nom, resultat, reelle!)
                    : modifie ? t.rejouer.calcul : t.rejouer.deplacez(nom, pilote.plan.length > 2)}
          </h1>
          {resultat && !resultat.gain && <p className="retard">{phraseRetard(nom, resultat)}</p>}
        </div>
        <div className="a-cote">
          <p>{pilote ? situation : <>{fiche.raison ? <Raison texte={fiche.raison} phrase /> : <CourseFermee fichier={fichier} />}. {fiche.place && situation}</>}</p>
          {pilote && !modifie && (
            <p className="mode-d-emploi">{t.rejouer.modeDEmploi(entier(TIRAGES))}</p>
          )}
          <p className="refus" role="status">{raison && <><Raison texte={raison} phrase />.</>}</p>
          {resultat && <Issues r={resultat} reelle={reelle!} />}
        </div>
      </div>
      <Scene fichier={fichier} code={code} double={double} ecart={ecart} horloge={horloge} absence={absence} legende={legende} />
      <div className="pupitre">
        <Lecteur horloge={horloge} vide={absence !== null} />
        <Relais fiche={fiche} tours={tours} vraisArrets={vraisArrets} plan={plan} refuse={!!raison} onDeplacer={(i, t) => choisir(deplacer(plan!, i, t, pilote!.fin))}
          onRetirer={(i) => {
            choisir(retirer(plan!, i))
            document.querySelector<HTMLElement>(plan!.length > 2 ? '.poignee' : '.temps input')?.focus()       // sans faire défiler jusqu'aux réglages
          }}>
          <Temps horloge={horloge} tour={tour} tours={tours} vide={absence !== null} />
        </Relais>
        <p className="legende-scene">{legende}</p>
        {resultat ? <PanneauResultat r={resultat} reelle={reelle!} enCours={enCours} /> : (
          <PanneauReel place={fiche.place} retard={tours - T.length + 1} arrets={vraisArrets} modifiable={!!pilote && !raison}
            ecart={course && fiche.place ? ecartAuPremier(course, code) : null} />
        )}
      </div>
      <div className="suite">
        <div>
          {pilote ? (
            <Reglages course={course!} pilote={pilote} plan={plan!} modifie={modifie} onPlan={choisir} onRetirer={supprimer}
              onReinitialiser={() => onChange({ plan: null, normal: false })}>{lien}</Reglages>
          ) : <div className="actions">{lien}</div>}
          <Avis pilote={pilote} plan={plan} normal={normal} purges={resultat?.purges ?? null} fiche={fiche} pilotes={fichier.pilotes}
            onNormal={(n) => onChange({ normal: n })} />
          <Legende etat={fiche.etat_piste} />
        </div>
        {resultat?.gain && <Pourquoi gain={resultat.gain} retard={resultat.retard} />}
      </div>
      {rival && T.length > 1 && <Ecart fichier={fichier} code={code} rival={rival} r={resultat} tour={tour} arrets={plan && arrets(plan)} onRival={setRival} onTour={(t) => setTour(Math.max(t, premier))} />}
    </div>
  )
}

/** Temps final d'un pilote, pénalités non purgées comprises. */
const final = (c: Course, j: number, n: number) => c.T[n][j] + resteReel(c, j)

function ecartAuPremier(c: Course, code: string): number | null {
  const n = c.tours
  const temps = c.pilotes.map((p, j) => (p.classe ? final(c, j, n) : NaN)).filter(Number.isFinite)
  const sien = final(c, c.pilotes.findIndex((p) => p.code === code), n)
  return Number.isFinite(sien) ? sien - Math.min(...temps) : null
}

/** Le pilote juste devant à l'arrivée ; pour le vainqueur, le deuxième ; pour un pilote non classé, le vainqueur. */
function rivalNaturel(f: FichierCourse, code: string): string | null {
  const { place } = f.pilotes.find((p) => p.code === code)!
  const classes = f.pilotes.filter((p) => p.place && p.code !== code).sort((a, b) => a.place! - b.place!)
  return (place && place > 1 ? classes.findLast((p) => p.place! < place) : classes[0])?.code ?? null
}

interface PropsAvis {
  pilote: Pilote | null
  plan: Plan | null
  normal: boolean
  purges: (number | null)[] | null
  fiche: FichierCourse['pilotes'][number]
  pilotes: FichierCourse['pilotes']
  onNormal: (normal: boolean) => void
}

/** Tout ce qu'il faut savoir du plan affiché. */
function Avis({ pilote, plan, normal, purges, fiche, pilotes, onNormal }: PropsAvis) {
  const { ecart_classement: ecart } = fiche
  const rates = pilote && plan ? suivreRates(pilote, plan, normal) : null
  return (
    <div className="avis">
      {pilote && [...pilote.rates].map(([tour, s]) => (
        <p key={tour}>
          {rates!.disparus.has(tour) ? t.avis.rateSupprime(tour, secondes(s)) : t.avis.rate(tour, secondes(s), normal)}
        </p>
      ))}
      {!!pilote?.rates.size && (
        <label className="case"><input type="checkbox" checked={normal} onChange={(e) => onNormal(e.target.checked)} />{t.avis.retirer}</label>
      )}
      {pilote?.penalites.map(([heure, secondes], i) => (
        <p key={heure}>{t.avis.penalite(secondes, pilote.purgesReelles[i], purges?.[i])}</p>
      ))}
      {ecart && (
        <p>
          {t.avis.classement(t.place(fiche.place!), t.place(ecart.calculee))}
          {ecart.cause && <> (<Raison texte={sansCodes(ecart.cause, pilotes)} />)</>}. {t.avis.comparees(t.place(ecart.calculee))}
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
      {vus.map((e) => <div key={e}><dt><i className={`zone-${e}`} />{t.etats[e].court} ({t.etats[e].nom.toLowerCase()}){t.deuxPoints}</dt><dd>{t.etats[e].sens}</dd></div>)}
    </dl>
  )
}
