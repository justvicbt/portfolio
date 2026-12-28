import { type CSSProperties, useEffect, useMemo, useState } from 'react'
import { type Adresse, ecrireAdresse, ecrirePlan, lireAdresse } from './adresse.ts'
import { useCalcul } from './calcul.ts'
import { Cadre } from './Cadre.tsx'
import { ChoixCourse, ChoixPilote, courseFermee } from './Choix.tsx'
import { type Index, useJson } from './donnees.ts'
import { Ecart } from './Ecart.tsx'
import {
  type Course, type FichierCourse, type Pilote, type Plan, arrets, lireCourse, preparerPilote, refus, resteReel, suivreRates,
} from './moteur/index.ts'
import { TIRAGES } from './moteur/resultat.ts'
import { Lecteur, Temps, useLecture } from './lecture.tsx'
import { heures, passages, suivreEcart, tourDeDepart, trouverCoequipier, voiture } from './piste.ts'
import { deplacer, dessinable, retirer } from './plan.ts'
import { CopierLien, Reglages } from './Reglages.tsx'
import { Relais, neutralisations } from './Relais.tsx'
import { Issues, PanneauReel, PanneauResultat, Pourquoi } from './Resultat.tsx'
import { Scene } from './Scene.tsx'
import {
  ETATS, causeClassement, de, enClair, entier, famille, laPlace, majuscule, phrase, phraseRetard, phraseSansTour, rang, secondes, tours as enTours,
} from './textes.ts'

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
    <a className={fichier.confiance.raison ? 'confiance longue' : 'confiance'} href="/fiabilite#confiance">
      Confiance : {fichier.confiance.niveau}{fichier.confiance.raison && `, ${enClair(fichier.confiance.raison)}`}
    </a>
  )
  return (
    <Cadre page="/" outils={outils} confiance={confiance}>
      {erreur && (
        <>
          <h1 className="attente">Cette course n'est pas disponible. Choisissez-en une autre dans la liste.</h1>
          <p><a href="/">Revenir à l'accueil</a></p>
        </>
      )}
      {!fichier && !erreur && <h1 className="attente">Chargement de la course</h1>}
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
  const absence = T.some(Number.isFinite) ? null : phraseSansTour(nom, fiche.raison)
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
    document.title = `${nom}, ${fichier.course.nom} ${fichier.course.saison} : rejouer la course`
  }, [nom, fichier])

  const lien = <CopierLien adresse={ecrireAdresse({ ...adresse, pilote: code })} />
  const reelle = fiche.ecart_classement?.calculee ?? fiche.place
  const double = useMemo(() => resultat && { T: resultat.milieu, arrets: new Set(arrets(plan!)) }, [resultat])
  const ecart = useMemo(() => double && suivreEcart({ T, arrets: vraisArrets }, { T: double.T, arrets: [...double.arrets] }, fiche.etat_piste), [double])
  const coequipier = trouverCoequipier(fichier, code)
  const legende = [double && `« Vous » est l'une des ${entier(TIRAGES)} simulations, ni la plus rapide ni la plus lente.`, coequipier && !absence && `En pointillé, son coéquipier ${famille(coequipier.nom, coequipier.code)}.`].filter(Boolean).join(' ')
  const horloge = useLecture(T, premier, tour, (t) => setTour(Math.max(t, premier)))
  const situation = fiche.place ? `Vraie course : ${rang(fiche.place)}${tours >= T.length ? `, avec ${enTours(tours - T.length + 1)} de retard` : ''}.` : `Vraie course : ${fiche.raison ? enClair(fiche.raison) : 'non classé'}.`
  return (
    <div className="rejouer" style={{ '--tours': tours } as CSSProperties}>
      <div className="reponse">
        <div>
          <h1 aria-live="polite">
            {!pilote ? `Vous pouvez voir la course ${de(nom)}, mais pas la modifier.`
              : raison ? "Ce plan n'est pas possible."
                : erreur ? 'Le calcul a échoué. Rechargez la page.'
                  : resultat ? phrase(nom, resultat, reelle!)
                    : modifie ? 'Calcul en cours' : `Déplacez ${pilote.plan.length > 2 ? 'un' : "l'"}${pilote.plan.length > 2 ? ' ' : ''}arrêt ${de(nom)}.`}
          </h1>
          {resultat && !resultat.gain && <p className="retard">{phraseRetard(resultat)}</p>}
        </div>
        <div className="a-cote">
          <p>{pilote ? situation : `${majuscule(fiche.raison ? enClair(fiche.raison) : courseFermee(fichier))}. ${fiche.place ? situation : ''}`}</p>
          {pilote && !modifie && (
            <p className="mode-d-emploi">
              Faites glisser la barre <span className="si-clair">noire</span><span className="si-sombre">blanche</span>. La course est alors rejouée {entier(TIRAGES)} fois,
              avec l'usure des pneus mesurée <span className="lie">ce jour-là</span>.
            </p>
          )}
          <p className="refus" role="status">{raison && `${majuscule(enClair(raison))}.`}</p>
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
  const purge = (tour: number | null) => (tour === null ? "ajoutée au temps d'arrivée" : `purgée à l'arrêt du tour ${tour}`)
  const purgeVoulue = (reelle: number | null, tour: number | null) => (reelle !== null && tour !== null ? `à celui du tour ${tour}` : purge(tour))
  return (
    <div className="avis">
      {pilote && [...pilote.rates].map(([tour, s]) => (
        <p key={tour}>
          {rates!.disparus.has(tour)
            ? `Vous avez supprimé l'arrêt raté du tour ${tour}, et les ${secondes(s)} perdues disparaissent avec lui.`
            : `L'arrêt raté du tour ${tour} a coûté ${secondes(s)} de plus qu'un arrêt normal. ${normal ? 'Ce temps est retiré ici.' : "Si vous déplacez l'arrêt, ce temps perdu le suit."}`}
        </p>
      ))}
      {!!pilote?.rates.size && (
        <label className="case"><input type="checkbox" checked={normal} onChange={(e) => onNormal(e.target.checked)} />Retirer ce temps perdu</label>
      )}
      {pilote?.penalites.map(([heure, secondes], i) => (
        <p key={heure}>
          La pénalité de {secondes} s est {purge(pilote.purgesReelles[i])} dans la vraie course
          {purges && (purges[i] === pilote.purgesReelles[i] ? ', comme dans votre plan' : `, et ${purgeVoulue(pilote.purgesReelles[i], purges[i])} dans votre plan`)}.
        </p>
      ))}
      {ecart && (
        <p>
          Le classement officiel donne la {laPlace(fiche.place!)}, et les heures de passage la {laPlace(ecart.calculee)}
          {ecart.cause && ` (${causeClassement(ecart.cause, pilotes)})`}. Les simulations sont comparées à la {laPlace(ecart.calculee)}.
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
