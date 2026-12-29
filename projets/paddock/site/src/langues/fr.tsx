import { DEPOT, LICENCE, type Langue } from '../adresse.ts'
import type { Causes, Gomme } from '../moteur/index.ts'
import type { Niveau } from '../niveaux.ts'
import type { Neutre } from '../piste.ts'

const LIE = '\u00a0'
const pluriel = (n: number, mot: string) => `${n}${LIE}${mot}${n > 1 ? 's' : ''}`
const rang = (n: number) => (n === 1 ? '1er' : `${n}e`)
export const de = (nom: string) => (/^[aeioué]/i.test(nom) ? `d'${nom}` : `de ${nom}`)
const EN_LETTRES = ['zéro', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix']
const enLettres = (n: number) => EN_LETTRES[n] ?? String(n)
const tours = (n: number) => `${enLettres(n)} tour${n > 1 ? 's' : ''}`
const jourEtMois = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', timeZone: 'UTC' })
const complet = new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long', timeZone: 'UTC' })
const liste = new Intl.ListFormat('fr-FR')

/** Motifs d'enquête de la direction de course. Les autres ne sont pas cités : ils sont en anglais. */
const MOTIFS: Record<string, string> = { 'yellow flag infringement': 'drapeaux jaunes non respectés', 'safety car infringement': 'infraction sous safety car' }

/** Les raisons écrites par le Python et par le moteur, dites plus simplement. Celles qui ne sont pas ici sont déjà bonnes. */
const RAISONS: [RegExp, string][] = [
  [/course en partie sous la pluie/, 'il a plu une partie de la course'],
  [/l'usure d'une gomme au moins est mal mesurée/, "l'usure d'au moins une gomme est mal mesurée"],
  [/perte aux stands reprise de l'autre saison/, "le temps perdu aux stands vient de l'autre saison"],
  [/une seule gomme a une usure estimée/, "l'usure n'a pu être mesurée que pour une seule gomme"],
  [/(\d+) arrêts mesurés sous drapeau vert, il en faut (\d+)/, "on n'a que $1 arrêts mesurés sous drapeau vert, et il en faut $2"],
  [/des tours manquent dans les données/, 'il manque des tours dans les données'],
  [/une gomme semble rajeunir en roulant/, "une gomme semble aller plus vite en vieillissant, la mesure n'est donc pas fiable"],
  [/moins de la moitié de la course/, 'moins de la moitié de la course parcourue'],
  [/un passage aux stands sans changement de pneus/, 'un passage aux stands sans changer de pneus'],
  [/un changement de pneus sans passage aux stands/, 'un changement de pneus sans passage aux stands dans les données'],
  [/une pénalité purgée sans changement de pneus/, 'une pénalité purgée sans changer de pneus'],
  [/l'usure du pneu (\S+) n'est pas estimée sur cette course/, "l'usure du pneu $1 n'a pas pu être mesurée sur cette course"],
  [/relais trop long, personne/, 'ce relais est trop long, personne'],
  [/le règlement impose deux gommes/, 'le règlement impose au moins deux gommes'],
  [/cette course imposait (\d+) trains/, 'cette course imposait au moins $1 trains'],
  [/dans nos heures, (.+) à l'officiel/, "d'après les heures de passage, $1 au classement officiel"],
]

export const fr = {
  langue: 'fr' as Langue,
  locale: 'fr-FR',
  autreLangue: 'English',

  pourCent: (x: string) => `${x}${LIE}%`,
  /** Après un mot qu'une définition explique. */
  deuxPoints: ' :',
  moinsDe: 'moins de',
  plusDe: 'plus de',
  rang,
  place: (n: number) => `${n === 1 ? '1re' : `${n}e`} place`,
  enLettres,
  nTours: (n: number) => pluriel(n, 'tour'),
  nCourses: (n: number) => pluriel(n, 'course'),
  nArrets: (n: number) => pluriel(n, 'arrêt'),
  jour: (date: string) => jourEtMois.format(new Date(date)).replace(/^1 /, '1er '),
  jourComplet: (date: string) => complet.format(new Date(date)).replace(/^1 /, '1er '),
  /** nom : celui du fichier de la course, en français. */
  nomCourse: (nom: string) => nom,

  gommes: { S: 'Tendre', M: 'Médium', H: 'Dur', I: 'Intermédiaire', W: 'Pluie' } as Record<Gomme, string>,
  etats: {
    S: { nom: 'Safety car', court: 'SC', sens: 'une voiture de sécurité mène le peloton au ralenti, et les écarts disparaissent.' },
    V: { nom: 'Voiture de sécurité virtuelle', court: 'VSC', sens: 'tout le monde ralentit et garde son écart.' },
    R: { nom: 'Drapeau rouge', court: 'Rouge', sens: 'la course est arrêtée. On change de pneus sans perdre de temps, et les écarts disparaissent.' },
  } as Record<Neutre, { nom: string; court: string; sens: string }>,
  /** Ce que veut dire la confiance d'une course, sur les pages Courses et Fiabilité. */
  niveaux: {
    solide: { nom: 'solide', sens: "l'usure des gommes que l'on peut choisir et la durée des arrêts sont bien mesurées." },
    fragile: { nom: 'fragile', sens: "une des mesures est incertaine, ou vient de l'autre saison. La course se rejoue quand même, avec une fourchette de résultats plus large." },
    indisponible: { nom: 'indisponible', sens: "il a plu, ou l'usure des pneus n'a pas pu être mesurée. Vous pouvez voir la vraie course, mais pas la rejouer." },
  } as Record<Niveau, { nom: string; sens: string }>,

  /**
   * Une raison du Python ou du moteur, comme elle s'affiche ; null : cette langue n'a pas de mots pour elle, et elle reste en français.
   * Une raison nouvelle ne doit jamais empêcher de publier une course.
   */
  raison: (ecrite: string): string | null =>
    RAISONS.reduce((r, [avant, apres]) => r.replace(avant, apres), ecrite)
      .replace(/après enquête \((.+)\)/, (_, motif: string) => (MOTIFS[motif] ? `après enquête pour ${MOTIFS[motif]}` : 'après enquête'))
      .replace(/^décalé par (.+)$/, (_, noms: string) => `à cause du reclassement ${liste.format(noms.split(', ').map(de))}`)
      .replace(/^(.+) : abandon, mais classé devant$/, (_, noms: string) =>
        (noms.includes(', ') ? `${liste.format(noms.split(', '))} ont abandonné, mais restent classés devant` : `${noms} a abandonné, mais reste classé devant`)),
  nonRejouable: 'Course non rejouable, car',

  phrase: {
    debut: (nom: string) => `Si les autres n'avaient rien changé, ${nom} aurait`,
    dans: (verbe: string, part: string) => `${verbe} dans ${part} des simulations`,
    et: (verbe: string, part: string) => `, et ${verbe} dans ${part}`,
    garderLa1re: 'gardé la 1re place',
    lAvoirPerdue: "l'aurait perdue",
    perdreLa1re: 'perdu la 1re place',
    lAvoirGardee: "l'aurait gardée",
    garder: (place: number) => `gardé sa ${place}e place`,
    lesDeux: (mieux: string, moins: string) => `, fait mieux dans ${mieux} et moins bien dans ${moins}`,
    mieux: 'fait mieux',
    moinsBien: 'fait moins bien',
    mieuxQue: (place: number) => `fait mieux que ${rang(place)}`,
    moinsBienQue: (place: number) => `fait moins bien que ${rang(place)}`,
    garderSaPlace: 'gardé sa place',
    moinsBienCourt: 'moins bien',
    /** « avec un tour de retard au lieu de deux tours », « dans le même tour que le premier ». */
    retard: (_nom: string, simule: number, reel: number, part: string) => {
      const comment = simule === 0 ? `dans le même tour que le premier au lieu ${de(tours(reel))} de retard`
        : `avec ${tours(simule)} de retard${reel ? ` au lieu ${de(tours(reel))}` : ''}`
      return `Il finit ${comment} dans ${part} des simulations.`
    },
    arrets: (nom: string, n: number, plus: boolean) => `Le vrai ${nom} a fait ${enLettres(n)} arrêt${n > 1 ? 's' : ''} ${plus ? 'de plus' : 'de moins'}.`,
    aHauteur: (nom: string) => `Vous êtes à hauteur du vrai ${nom}.`,
    avance: (nom: string, ecart: string, devant: boolean) => `Vous avez ${ecart} ${devant ? "d'avance" : 'de retard'} sur le vrai ${nom}.`,
    /** Pourquoi la maquette n'a rien à montrer d'un pilote qui n'a bouclé aucun tour. */
    sansTour: (nom: string, raison: string | null) =>
      (raison === 'abandon' ? `${nom} a abandonné au premier tour.` : raison === "n'a pas pris le départ" ? `${nom} n'a pas pris le départ.` : `${nom} n'a bouclé aucun tour.`),
  },

  cadre: {
    pages: { rejouer: 'Rejouer', courses: 'Courses', fiabilite: 'Fiabilité', methode: 'Méthode' },
    navigation: 'Pages',
    menu: 'Menu',
    theme: 'Thème',
    themes: { auto: 'Thème du système', clair: 'Thème clair', sombre: 'Thème sombre' },
    projet: <>Un projet de Victor Bessaguet. Les autres sont sur <a href={DEPOT}>mon portfolio GitHub</a>.</>,
    donnees: <>Données : <a href="https://openf1.org">OpenF1</a>, <a href={LICENCE}>CC BY-NC-SA 4.0</a>. <a href="/methode#mentions">Mentions</a>.</>,
  },
  introuvable: {
    onglet: 'Page introuvable',
    titre: "Cette page n'existe pas",
    texte: <>L'adresse est peut-être mal écrite. Vous pouvez <a href="/">revenir à l'accueil</a> ou choisir une course dans <a href="/courses">la liste</a>.</>,
  },
  courses: {
    titre: 'Choisissez une course à rejouer',
    erreur: "La liste des courses n'a pas pu être lue. Rechargez la page.",
    miseAJour: (jour: string) => `Dernière mise à jour : ${jour}.`,
    saison: (annee: number) => `Saison ${annee}`,
    colonnes: { date: 'Date', course: 'Course', confiance: 'Confiance', modifiables: 'Pilotes modifiables' },
    aucun: 'aucun',
    /** Après le nombre, sur téléphone. */
    modifiables: (n: number): string => (n > 1 ? ' modifiables' : ' modifiable'),
  },
  choix: {
    course: 'Course',
    consulter: ' (à consulter seulement)',
    pilote: 'Pilote : ',
    unSeul: "On ne modifie qu'un pilote à la fois. Si vous en choisissez un autre, vous repartez de la vraie course.",
  },
  rejouer: {
    onglet: (nom: string, course: string) => `${nom}, ${course} : rejouer la course`,
    confiance: 'Confiance : ',
    absente: "Cette course n'est pas disponible. Choisissez-en une autre dans la liste.",
    accueil: "Revenir à l'accueil",
    chargement: 'Chargement de la course',
    consulter: (nom: string) => `Vous pouvez voir la course ${de(nom)}, mais pas la modifier.`,
    impossible: "Ce plan n'est pas possible.",
    echec: 'Le calcul a échoué. Rechargez la page.',
    calcul: 'Calcul en cours',
    deplacez: (nom: string, plusieurs: boolean) => `Déplacez ${plusieurs ? 'un ' : "l'"}arrêt ${de(nom)}.`,
    vraieCourse: 'Vraie course : ',
    enRetard: (n: number) => `, avec ${tours(n)} de retard`,
    nonClasse: 'non classé',
    modeDEmploi: (simulations: string) => (
      <>
        Faites glisser la barre <span className="si-clair">noire</span><span className="si-sombre">blanche</span>. La course est alors
        rejouée {simulations} fois, avec l'usure des pneus mesurée <span className="lie">ce jour-là</span>.
      </>
    ),
    legendeVous: (simulations: string) => `« Vous » est l'une des ${simulations} simulations, ni la plus rapide ni la plus lente.`,
    legendeCoequipier: (nom: string) => `En pointillé, son coéquipier ${nom}.`,
  },
  avis: {
    rateSupprime: (tour: number, s: string) => `Vous avez supprimé l'arrêt raté du tour ${tour}, et les ${s} perdues disparaissent avec lui.`,
    rate: (tour: number, s: string, retire: boolean) =>
      `L'arrêt raté du tour ${tour} a coûté ${s} de plus qu'un arrêt normal. ${retire ? 'Ce temps est retiré ici.' : "Si vous déplacez l'arrêt, ce temps perdu le suit."}`,
    retirer: 'Retirer ce temps perdu',
    /** reelle, voulue : tour d'arrêt où la pénalité est purgée ; null : elle s'ajoute au temps d'arrivée. voulue absente : pas encore de calcul. */
    penalite: (secondes: number, reelle: number | null, voulue: number | null | undefined) => {
      const purge = (tour: number | null) => (tour === null ? "ajoutée au temps d'arrivée" : `purgée à l'arrêt du tour ${tour}`)
      const suite = voulue === undefined ? '' : voulue === reelle ? ', comme dans votre plan'
        : `, et ${reelle !== null && voulue !== null ? `à celui du tour ${voulue}` : purge(voulue)} dans votre plan`
      return `La pénalité de ${secondes} s est ${purge(reelle)} dans la vraie course${suite}.`
    },
    classement: (officielle: string, calculee: string) => `Le classement officiel donne la ${officielle}, et les heures de passage la ${calculee}`,
    comparees: (calculee: string) => `Les simulations sont comparées à la ${calculee}.`,
  },
  scene: {
    titre: 'Sur le circuit',
    maquette: (tour: number) => `Maquette du circuit et position des voitures au tour ${tour}`,
    pointDeVue: 'Point de vue',
    circuit: 'Tout le circuit',
    suivre: 'Suivre',
    dessus: 'Du dessus',
    tourner: { gauche: 'Tourner à gauche', droite: 'Tourner à droite' },
    vous: 'Vous',
    enVrai: 'En vrai',
    nomEnVrai: (nom: string) => `${nom} en vrai`,
    auxStands: (nom: string, vrai: boolean) => `${vrai ? 'Le vrai ' : ''}${nom} est aux stands`,
    vousAuxStands: 'Vous êtes aux stands',
  },
  lecteur: { lire: 'Lecture', pause: 'Pause', vitesse: 'Vitesse de lecture', tourAffiche: 'Tour affiché' },
  relais: {
    reel: 'Réel',
    vous: 'Vous',
    inconnus: 'Inconnus',
    tour: (n: number) => `tour ${n}`,
    arret: (n: number) => `Arrêt ${n}`,
  },
  reglages: {
    titre: 'Vos relais',
    colonnes: { relais: 'Relais', pneus: 'Pneus', duree: 'Durée', arret: 'Arrêt' },
    pneusDuRelais: (n: number) => `Pneus du relais ${n}`,
    deja: (tours: string) => `déjà ${tours}`,
    plusTot: 'Plus tôt',
    unTourPlusTot: 'Un tour plus tôt',
    arretPlusTot: (n: number) => `Arrêt ${n} : un tour plus tôt`,
    plusTard: 'Plus tard',
    unTourPlusTard: 'Un tour plus tard',
    arretPlusTard: (n: number) => `Arrêt ${n} : un tour plus tard`,
    supprimer: 'Supprimer',
    supprimerArret: (n: number) => `Supprimer l'arrêt ${n}`,
    sous: { S: 'sous safety car', V: 'sous VSC', R: 'sous drapeau rouge' } as Record<Neutre, string>,
    arrivee: 'arrivée',
    ajouter: 'Ajouter un arrêt',
    reinitialiser: 'Réinitialiser',
    copier: 'Copier le lien',
    copie: 'Lien copié',
    refusee: 'Copie refusée',
  },
  resultat: {
    mieux: (place: number) => ({ long: `Mieux que ${rang(place)} :`, court: 'Mieux' }),
    pareil: (place: number) => ({ long: `${rang(place)}, comme en vrai :`, court: 'Pareil' }),
    moins: { long: 'Moins bien :', court: 'Moins bien' },
    places: "Place à l'arrivée",
    autre: 'autre',
    vraiePlace: 'vraie place',
    pourquoi: "D'où vient le temps gagné ou perdu",
    causesTitre: 'Secondes gagnées ou perdues, en moyenne sur les simulations',
    causes: {
      pneus: { nom: 'Pneus', sens: "pneus plus neufs ou plus usés qu'en vrai, tour après tour" },
      arrets: { nom: 'Arrêts', sens: "arrêts en plus ou en moins, plus lents ou plus rapides qu'en vrai" },
      rates: { nom: 'Arrêt raté', sens: "temps perdu à l'arrêt raté, retiré ou déplacé" },
      trafic: { nom: 'Trafic et duels', sens: "temps perdu derrière d'autres voitures, ou gagné en roulant seul" },
      neutralisations: { nom: 'Neutralisations', sens: 'écarts effacés derrière la safety car ou sous drapeau rouge' },
      penalites: { nom: 'Pénalités', sens: "secondes payées à un autre arrêt, ou ajoutées à l'arrivée" },
    } as Record<keyof Causes, { nom: string; sens: string }>,
    gainMoyen: 'Gain moyen',
    lireLesBarres: (part: string) => `À droite du trait, c'est du temps gagné, à gauche du temps perdu. La ligne grise couvre ${part} des simulations.`,
    tourPerdu: (dePlus: boolean, part: string) => `Il perd un tour${dePlus ? ' de plus' : ''} dans ${part} des simulations. `,
    tourRepris: (part: string) => `Il reprend un tour dans ${part} des simulations. `,
    pasDeSecondes: 'Ces simulations comptent pour la place, mais pas pour les secondes.',
    tempsGagne: "Temps gagné à l'arrivée",
    gain: (moyenne: string, part: string, bas: string, haut: string) => (
      <>Temps gagné : <strong>{moyenne}&nbsp;s</strong> en moyenne. Dans {part} des simulations, entre {bas} et {haut}&nbsp;s.</>
    ),
    sansGain: "Le nombre de tours n'est plus le même que dans la vraie course, donc un écart en secondes n'aurait pas de sens.",
    vraieCourse: 'La vraie course',
    place: 'Place',
    nonClasse: 'non classé',
    derriere: 'Derrière le premier',
    toursDeRetard: tours,
    arrets: (n: number): string => (n > 1 ? 'Arrêts' : 'Arrêt'),
    auxTours: (arrets: number[]) => (arrets.length ? `tour ${arrets.join(', ')}` : 'aucun'),
    changez: "Changez le plan pour voir ici la place à l'arrivée et le temps gagné, et plus bas d'où il vient.",
  },
  ecart: {
    titre: 'Écart avec',
    rival: 'Rival',
    finDuTour: (n: number) => `Fin du tour ${n}`,
    depart: 'Départ',
    reel: 'Réel : ',
    vous: 'Vous : ',
    pasDeTemps: 'pas de temps à ce tour',
    egalite: 'à égalité',
    devant: 'devant',
    derriere: 'derrière',
    courbe: (nom: string, rival: string, tour: number, ecart: string) =>
      `Écart entre ${nom} et ${rival}, tour par tour. À la fin du tour ${tour}, vraie course : ${ecart}.`,
    arret: 'arrêt',
    jusqua: (s: string) => `zone jusqu'à ${s}${LIE}s`,
    legende: (part: string, coupee: boolean) =>
      `Le trait épais suit la même simulation que « Vous » sur le circuit. À chaque tour, ${part} des simulations passent dans la zone grise${coupee ? ', coupée au bord du cadre' : ''}.`,
    legendeArret: "Là où il est écrit « arrêt », l'un des deux s'est arrêté mais pas encore l'autre, et la courbe sort du cadre.",
  },

  fiabilite: () => import('./fr-fiabilite.tsx').then((m) => m.textes),
  methode: () => import('./fr-methode.tsx').then((m) => m.textes),
}

/** Toutes les langues ont cette forme : un texte oublié empêche la compilation. */
export type Textes = typeof fr
