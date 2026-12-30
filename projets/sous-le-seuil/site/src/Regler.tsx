import { type RefObject, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { type Etat, ecrireAdresse, lireAdresse } from './adresse.ts'
import { Entete, Pied } from './Cadre.tsx'
import { Fiche } from './Fiche.tsx'
import { t } from './langue.ts'
import {
  DESACTIVE, type Donnees, type Reglage, changer, dossiers, memes, parJour, quiPassent, seul, unCranPlusBas, utiles, vus,
} from './moteur/index.ts'
import { type Cotes, disposer } from './scene.ts'
import { Scene } from './Scene.tsx'

/** Le temps de lâcher le curseur ou de finir une série de touches. */
const ATTENTE_ANNONCE_MS = 600

function useEtat(d: Donnees): [Etat, (e: Partial<Etat>) => void] {
  const [etat, setEtat] = useState(() => lireAdresse(new URL(location.href), d))
  useEffect(() => {                  // Safari refuse plus de 100 changements d'adresse en 30 s : on attend la fin du geste
    const noter = () => history.replaceState(null, '', ecrireAdresse(etat, d, t.langue))
    const id = setTimeout(noter, 250)
    // Même si l'on part aussitôt vers une autre page, Retour ramène à ce réglage.
    const partir = (e: MouseEvent) => {
      if ((e.target as Element).closest('a')) noter()
    }
    addEventListener('click', partir, true)
    return () => {
      clearTimeout(id)
      removeEventListener('click', partir, true)
    }
  }, [etat, d])
  return [etat, (e) => setEtat((avant) => ({ ...avant, ...e }))]
}

export function Regler({ d, cotes }: { d: Donnees; cotes: Cotes }) {
  const [etat, poser] = useEtat(d)
  const { reglage, scenario } = etat
  const [choix, setChoix] = useState<number | null>(null)
  /** Une par ouverture de la fiche : elle prend alors le focus. */
  const [ouverture, setOuverture] = useState(0)
  const [tenu, setTenu] = useState(false)
  const origine = useRef<HTMLElement | null>(null)
  const curseur = useRef<HTMLInputElement>(null)
  const scene = useRef<HTMLDivElement>(null)
  const retenirLaScene = useSceneStable(scene, reglage)
  const regler = (e: Partial<Etat>) => {
    retenirLaScene()
    poser(e)
  }

  const cran = reglage[scenario]
  const total = dossiers(d, reglage)
  const passent = d.reseaux.length - vus(d, reglage)
  const titre = t.titre(parJour(d, total), passent, d.reseaux.length)
  const disposition = useMemo(() => disposer(d, scenario, cotes), [d, scenario, cotes.largeur, cotes.marge])
  const annonce = useAnnonce(titre.join(' '), tenu)

  const ouvrir = (rang: number, depuis: HTMLElement) => {
    origine.current = depuis
    setChoix(rang)
    setOuverture((n) => n + 1)
  }
  const fermer = () => {
    setChoix(null)
    origine.current?.focus()
  }
  /** Le suivant dans l'ordre du moins cher au plus cher. */
  const suivant = () => {
    const ordre = quiPassent(d, reglage)
    return ordre.length ? ordre[(ordre.findIndex((r) => r.rang === choix) + 1) % ordre.length].rang : null
  }
  const revenir = () => {
    regler({ reglage: d.retenu })
    setChoix(null)
    curseur.current?.focus({ preventScroll: true })        // le bouton utilisé disparaît
  }

  const montrer = passent
    ? <button type="button" className="montrer" onClick={(e) => ouvrir(suivant()!, e.currentTarget)}>{t.montrer}</button>
    : <p>{t.tousVus}</p>
  const marge = t.plusBas(unCranPlusBas(d, reglage, scenario))
  const large = cotes.format === 'large'
  return (
    <>
      <div className="jour">
        <Entete page="regler" adresses={{ fr: ecrireAdresse(etat, d, 'fr'), en: ecrireAdresse(etat, d, 'en') }} />
        <main>
          <h1><span>{titre[0]} </span><span>{titre[1]}</span></h1>
          <p className="invisible" role="status">{annonce}</p>
          <p className="utilite">{t.utilite(utiles(d, reglage), total)}</p>
          <div className="onglets" role="group" aria-label={t.choixScenario}>
            {t.scenarios.map((nom, i) => (
              <button key={nom} type="button" aria-pressed={i === scenario} onClick={() => poser({ scenario: i })}>
                <span className="nom">{nom}</span> <span className="valeur">{t.seuil(i, d.crans[i][reglage[i]] ?? null)}</span>
              </button>
            ))}
          </div>
          <div className="explication">
            <p>{t.explication(scenario, cran === DESACTIVE ? null : parJour(d, dossiers(d, seul(scenario, cran))))}</p>
            {memes(reglage, d.retenu) ? <p className="retenu">{t.retenu}</p> : <button type="button" className="lien" onClick={revenir}>{t.revenir}</button>}
          </div>
          <div className="legendes">
            <p style={{ width: cotes.gauche }}><strong>{t.cherchez[0]}</strong> {t.cherchez[1]}</p>
            <p style={{ width: cotes.droite }}><strong>{t.coute[0]}</strong> {t.coute[1]}</p>
          </div>
        </main>
      </div>
      <Scene
        scene={scene} d={d} cotes={cotes} disposition={disposition} reglage={reglage} scenario={scenario} choix={choix} curseur={curseur}
        marge={marge} montrer={large ? montrer : null}
        onRegler={(c) => regler({ reglage: changer(reglage, scenario, c) })} onOuvrir={ouvrir} onTenir={setTenu}
      >
        {choix !== null && (
          <Fiche
            d={d} reseau={d.reseaux[choix]} reglage={reglage} cotes={cotes} disposition={disposition} cran={cran} ouverture={ouverture}
            autre={quiPassent(d, reglage).some((r) => r.rang !== choix)}
            onFermer={fermer} onAutre={() => setChoix(suivant())}
            onEssayer={(s, c) => regler({ reglage: changer(reglage, s, c), scenario: s })}
          />
        )}
      </Scene>
      <Pied page="regler">
        {!large && (
          <div className="sous-la-scene">
            <p>{marge}</p>
            <p className="discret">{t.disque}</p>
            {montrer}
          </div>
        )}
      </Pied>
    </>
  )
}

/** Quand un texte du haut gagne ou perd une ligne, la page défile d'autant : la scène ne saute pas sous le doigt. */
function useSceneStable(scene: RefObject<HTMLDivElement | null>, reglage: Reglage): () => void {
  const avant = useRef<number | null>(null)
  useLayoutEffect(() => {
    if (avant.current !== null) scrollBy(0, scene.current!.getBoundingClientRect().top - avant.current)
    avant.current = null
  }, [reglage])
  return () => {
    avant.current = scene.current!.getBoundingClientRect().top
  }
}

/** Le titre, dit au lecteur d'écran une fois le geste fini, et jamais au chargement. */
function useAnnonce(titre: string, tenu: boolean): string {
  const [annonce, setAnnonce] = useState('')
  const premier = useRef(titre)
  useEffect(() => {
    if (tenu || (titre === premier.current && !annonce)) return
    const id = setTimeout(() => setAnnonce(titre), ATTENTE_ANNONCE_MS)
    return () => clearTimeout(id)
  }, [titre, tenu, annonce])
  return annonce
}
