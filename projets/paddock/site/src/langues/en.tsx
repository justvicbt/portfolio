import { DEPOT, LICENCE } from '../adresse.ts'
import type { Textes } from './fr.tsx'

const LIE = '\u00a0'
const pluriel = (n: number, mot: string) => `${n}${LIE}${mot}${n === 1 ? '' : 's'}`
const rang = (n: number) => `${n}${n % 100 > 10 && n % 100 < 14 ? 'th' : (['th', 'st', 'nd', 'rd'][n % 10] ?? 'th')}`
const EN_LETTRES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
const enLettres = (n: number) => EN_LETTRES[n] ?? String(n)
const tours = (n: number) => `${enLettres(n)} lap${n === 1 ? '' : 's'}`
const jourEtMois = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'long', timeZone: 'UTC' })
const complet = new Intl.DateTimeFormat('en-GB', { dateStyle: 'long', timeZone: 'UTC' })
const liste = new Intl.ListFormat('en-GB')

/** Les noms de courses de src/paddock/rejeu/export.py. */
const COURSES: Record<string, string> = {
  Australie: 'Australia', Chine: 'China', Japon: 'Japan', Bahreïn: 'Bahrain', 'Arabie saoudite': 'Saudi Arabia', 'Émilie-Romagne': 'Emilia-Romagna',
  Barcelone: 'Barcelona', Autriche: 'Austria', 'Grande-Bretagne': 'Great Britain', Belgique: 'Belgium', Hongrie: 'Hungary', 'Pays-Bas': 'Netherlands',
  Italie: 'Italy', Espagne: 'Spain', Azerbaïdjan: 'Azerbaijan', Malaisie: 'Malaysia', Singapour: 'Singapore', 'États-Unis': 'United States', Mexique: 'Mexico',
  Brésil: 'Brazil', 'Abou Dhabi': 'Abu Dhabi', Turquie: 'Turkey',
}

const GOMMES: Record<string, string> = { tendre: 'soft', médium: 'medium', dur: 'hard', intermédiaire: 'intermediate', pluie: 'wet', inconnu: 'unknown' }
const gomme = (nom: string) => GOMMES[nom] ?? nom.toLowerCase()

/** Toutes les raisons que le Python et le moteur peuvent écrire : tests/langues.test.ts les relit dans le code. */
const RAISONS: [RegExp, string | ((...parties: string[]) => string)][] = [
  [/^abandon$/, 'retired'],
  [/^disqualifié$/, 'disqualified'],
  [/^n'a pas pris le départ$/, 'did not start'],
  [/^des tours manquent dans les données$/, 'laps are missing from the data'],
  [/^pneus inconnus sur une partie de la course$/, 'tyres unknown for part of the race'],
  [/^moins de la moitié de la course$/, 'less than half of the race completed'],
  [/^un changement de pneus sans passage aux stands$/, 'a tyre change with no pit stop in the data'],
  [/^un passage aux stands sans changement de pneus$/, 'a trip through the pits without changing tyres'],
  [/^un arrêt bien plus long qu'un changement de pneus$/, 'a stop much longer than a tyre change'],
  [/^une pénalité purgée sans changement de pneus$/, 'a penalty served without changing tyres'],
  [/^l'usure d'une de ses gommes n'a pas pu être mesurée$/, 'tyre wear could not be measured for one of the compounds used'],

  [/^course en partie sous la pluie$/, 'it rained for part of the race'],
  [/^l'usure des pneus (?:n'est pas estimable|n'a pas pu être mesurée)$/, 'tyre wear could not be measured'],
  [/^une seule gomme a une usure estimée$/, 'tyre wear could be measured for only one compound'],
  [/^une gomme semble rajeunir .+$/, "one compound seems to get faster as it ages, so the measurement isn't reliable"],
  [/^(\d+) arrêts mesurés sous drapeau vert, il en faut (\d+)$/, (n, requis) => `only ${pluriel(Number(n), 'stop')} could be measured under green flag, and ${requis} are needed`],
  [/^perte aux stands reprise de l'autre saison$/, 'the time lost in the pits comes from the other season'],
  [/^l'usure d'une gomme au moins (?:n'est pas significative|est mal mesurée)$/, 'tyre wear is poorly measured for at least one compound'],
  [/^(\d+) pilotes ont roulé en (.+), une gomme dont l'usure n'a pas pu être mesurée$/, (n, gommes) =>
    `${n} drivers used the ${gommes.split(' ou ').map(gomme).join(' or ')}, a compound whose wear could not be measured`],

  [/^les tours d'arrêt ne se suivent pas$/, 'the stop laps are not in order'],
  [/^l'usure (?:du pneu|de la gomme) (\S+) n'est pas estimée sur cette course$/, (nom) => `tyre wear could not be measured for the ${gomme(nom)} compound in this race`],
  [/^relais trop long ?[,:] personne n'a dépassé (\d+) tours en (\S+) ce jour-là$/, (n, nom) => `this stint is too long, nobody went past ${pluriel(Number(n), 'lap')} on the ${gomme(nom)} that day`],
  [/^le règlement impose deux gommes différentes$/, 'the rules require at least two different compounds'],
  [/^cette course imposait (\d+) trains de pneus$/, 'this race required at least $1 sets of tyres'],
  [/^Monaco 2025 imposait trois trains de pneus$/, 'Monaco 2025 required at least three sets of tyres'],

  [/^décalé par (.+)$/, (noms) => `because ${liste.format(noms.split(', '))} ${noms.includes(', ') ? 'were' : 'was'} reclassified`],
  [/^(.+) : abandon, mais classé devant$/, (noms) => `${liste.format(noms.split(', '))} retired but ${noms.includes(', ') ? 'are' : 'is'} still classified ahead`],
  [/^(\d+) s ajoutées après l'arrivée$/, '$1 s added after the finish'],
  [/^pénalité de (\d+) s annulée après l'arrivée$/, '$1 s penalty cancelled after the finish'],
  [/^(\d+),(\d+) s entre (.+) et (.+) dans nos heures, (\d+),(\d+) s à l'officiel$/, '$1.$2 s between $3 and $4 in the timing data, $5.$6 s in the official classification'],
  [/^(\d+) tour de moins au classement officiel(?:, après enquête \((.+)\))?$/, (n, motif) =>
    `${pluriel(Number(n), 'lap')} fewer in the official classification${motif ? `, after an investigation (${motif})` : ''}`],
  [/^sanction probable après enquête \((.+)\), sans écart officiel pour la chiffrer$/, 'probable penalty after an investigation ($1), with no official gap to put a figure on it'],
]

function raison(ecrite: string): string | null {
  for (const [motif, dit] of RAISONS) {
    const m = motif.exec(ecrite)
    if (m) return typeof dit === 'string' ? ecrite.replace(motif, dit) : dit(...m.slice(1))
  }
  const [, n, reste] = /^(\d+) pilotes : (.+)$/.exec(ecrite) ?? []
  const dit = reste && raison(reste)
  return dit ? `${n} drivers: ${dit}` : null
}

export const en: Textes = {
  langue: 'en',
  locale: 'en-GB',
  autreLangue: 'Français',

  pourCent: (x) => `${x}%`,
  deuxPoints: ':',
  moinsDe: 'less than',
  plusDe: 'more than',
  rang,
  place: (n) => `${rang(n)} place`,
  enLettres,
  nTours: (n) => pluriel(n, 'lap'),
  nCourses: (n) => pluriel(n, 'race'),
  nArrets: (n) => pluriel(n, 'stop'),
  jour: (date) => jourEtMois.format(new Date(date)),
  jourComplet: (date) => complet.format(new Date(date)),
  nomCourse: (nom) => COURSES[nom] ?? nom,

  gommes: { S: 'Soft', M: 'Medium', H: 'Hard', I: 'Intermediate', W: 'Wet' },
  etats: {
    S: { nom: 'Safety car', court: 'SC', sens: 'a safety car leads the field at low speed, and the gaps disappear.' },
    V: { nom: 'Virtual safety car', court: 'VSC', sens: 'everyone slows down and keeps their gap.' },
    R: { nom: 'Red flag', court: 'Red', sens: 'the race is stopped. Tyres can be changed without losing time, and the gaps disappear.' },
  },
  niveaux: {
    solide: { nom: 'solid', sens: 'tyre wear for the compounds you can choose and the length of the stops are well measured.' },
    fragile: { nom: 'limited', sens: 'one of the measurements is uncertain, or comes from the other season. The race can still be replayed, with a wider range of results.' },
    indisponible: { nom: 'not available', sens: 'it rained, or tyre wear could not be measured. You can watch the actual race, but not replay it.' },
  },

  raison,
  nonRejouable: "This race can't be replayed because",

  phrase: {
    debut: (nom) => `If no one else had changed anything, ${nom} would have`,
    dans: (verbe, part) => `${verbe} in ${part} of simulations`,
    et: (verbe, part) => `, and ${verbe} in ${part}`,
    garderLa1re: 'kept 1st place',
    lAvoirPerdue: 'lost it',
    perdreLa1re: 'lost 1st place',
    lAvoirGardee: 'kept it',
    garder: (place) => `kept ${rang(place)} place`,
    lesDeux: (mieux, moins) => `, finished higher in ${mieux} and lower in ${moins}`,
    mieux: 'finished higher',
    moinsBien: 'finished lower',
    mieuxQue: (place) => `finished higher than ${rang(place)}`,
    moinsBienQue: (place) => `finished lower than ${rang(place)}`,
    garderSaPlace: 'kept the same place',
    moinsBienCourt: 'lower',
    retard: (nom, simule, reel, part) => {
      const comment = simule === 0 ? `on the lead lap instead of ${tours(reel)} down` : `${tours(simule)} down${reel ? ` instead of ${enLettres(reel)}` : ''}`
      return `${nom} finishes ${comment} in ${part} of simulations.`
    },
    arrets: (nom, n, plus) => `The actual ${nom} has made ${enLettres(n)} ${plus ? 'more' : 'fewer'} stop${n === 1 ? '' : 's'}.`,
    aHauteur: (nom) => `You are level with the actual ${nom}.`,
    avance: (nom, ecart, devant) => `You are ${ecart} ${devant ? 'ahead of' : 'behind'} the actual ${nom}.`,
    sansTour: (nom, ecrite) =>
      (ecrite === 'abandon' ? `${nom} retired on the first lap.` : ecrite === "n'a pas pris le départ" ? `${nom} did not start.` : `${nom} did not complete a lap.`),
  },

  cadre: {
    pages: { rejouer: 'Replay', courses: 'Races', fiabilite: 'Accuracy', methode: 'Method' },
    navigation: 'Pages',
    menu: 'Menu',
    theme: 'Theme',
    themes: { auto: 'System theme', clair: 'Light theme', sombre: 'Dark theme' },
    projet: <>A project by Victor Bessaguet. The others are in <a href={DEPOT}>my GitHub portfolio</a>.</>,
    donnees: <>Data: <a href="https://openf1.org">OpenF1</a>, <a href={LICENCE}>CC BY-NC-SA 4.0</a>. <a href="/en/method#mentions">Legal notice</a>.</>,
  },
  introuvable: {
    onglet: 'Page not found',
    titre: "This page doesn't exist",
    texte: <>The address may be misspelt. You can <a href="/en">go back to the home page</a> or pick a race from <a href="/en/races">the list</a>.</>,
  },
  courses: {
    titre: 'Choose a race to replay',
    erreur: 'The list of races could not be read. Reload the page.',
    miseAJour: (jour) => `Last updated: ${jour}.`,
    saison: (annee) => `${annee} season`,
    colonnes: { date: 'Date', course: 'Race', confiance: 'Confidence', modifiables: 'Drivers you can change' },
    aucun: 'none',
    modifiables: () => ' can be changed',
  },
  choix: {
    course: 'Race',
    consulter: ' (view only)',
    pilote: 'Driver: ',
    unSeul: 'You can only change one driver at a time. If you pick another one, you start again from the actual race.',
  },
  rejouer: {
    onglet: (nom, course) => `${nom}, ${course}: replay the race`,
    confiance: 'Confidence: ',
    absente: "This race isn't available. Pick another one from the list.",
    accueil: 'Back to the home page',
    chargement: 'Loading the race',
    consulter: (nom) => `You can watch ${nom}'s race, but not change it.`,
    impossible: "This plan isn't possible.",
    echec: 'The calculation failed. Reload the page.',
    calcul: 'Calculating',
    deplacez: (nom, plusieurs) => (plusieurs ? `Move one of ${nom}'s pit stops.` : `Move ${nom}'s pit stop.`),
    vraieCourse: 'Actual race: ',
    enRetard: (n) => `, ${tours(n)} down`,
    nonClasse: 'not classified',
    modeDEmploi: (simulations) => (
      <>
        Drag the <span className="si-clair">black</span><span className="si-sombre">white</span> bar. The race is then replayed {simulations} times,
        with the tyre wear measured <span className="lie">that day</span>.
      </>
    ),
    legendeVous: (simulations) => `“You” is one of the ${simulations} simulations, neither the fastest nor the slowest.`,
    legendeCoequipier: (nom) => `The dashed outline is team-mate ${nom}.`,
  },
  avis: {
    rateSupprime: (tour, s) => `You removed the slow stop on lap ${tour}, and the ${s} it cost disappear with it.`,
    rate: (tour, s, retire) => `The slow stop on lap ${tour} cost ${s} more than a normal stop. ${retire ? 'That time is removed here.' : 'If you move the stop, the lost time moves with it.'}`,
    retirer: 'Remove this lost time',
    penalite: (secondes, reelle, voulue) => {
      const purge = (tour: number | null) => (tour === null ? 'added to the finishing time' : `served at the stop on lap ${tour}`)
      const suite = voulue === undefined ? '' : voulue === reelle ? ', as in your plan'
        : `, and ${reelle !== null && voulue !== null ? `at the one on lap ${voulue}` : purge(voulue)} in your plan`
      return `The ${secondes} s penalty is ${purge(reelle)} in the actual race${suite}.`
    },
    classement: (officielle, calculee) => `The official classification gives ${officielle}, and the timing data ${calculee}`,
    comparees: (calculee) => `The simulations are compared with ${calculee}.`,
  },
  scene: {
    titre: 'On track',
    maquette: (tour) => `View of the circuit and position of the cars on lap ${tour}`,
    pointDeVue: 'Point of view',
    circuit: 'Full circuit',
    suivre: 'Follow',
    dessus: 'From above',
    tourner: { gauche: 'Rotate left', droite: 'Rotate right' },
    vous: 'You',
    enVrai: 'Actual',
    nomEnVrai: (nom) => `Actual ${nom}`,
    auxStands: (nom, vrai) => `${vrai ? 'The actual ' : ''}${nom} is in the pits`,
    vousAuxStands: 'You are in the pits',
  },
  lecteur: { lire: 'Play', pause: 'Pause', vitesse: 'Playback speed', tourAffiche: 'Lap shown' },
  relais: {
    reel: 'Actual',
    vous: 'You',
    inconnus: 'Unknown',
    tour: (n) => `lap ${n}`,
    arret: (n) => `Stop ${n}`,
  },
  reglages: {
    titre: 'Your stints',
    colonnes: { relais: 'Stint', pneus: 'Tyres', duree: 'Length', arret: 'Stop' },
    pneusDuRelais: (n) => `Tyres for stint ${n}`,
    deja: (tours) => `already ${tours} old`,
    plusTot: 'Earlier',
    unTourPlusTot: 'One lap earlier',
    arretPlusTot: (n) => `Stop ${n}: one lap earlier`,
    plusTard: 'Later',
    unTourPlusTard: 'One lap later',
    arretPlusTard: (n) => `Stop ${n}: one lap later`,
    supprimer: 'Remove',
    supprimerArret: (n) => `Remove stop ${n}`,
    sous: { S: 'under safety car', V: 'under VSC', R: 'under red flag' },
    arrivee: 'finish',
    ajouter: 'Add a stop',
    reinitialiser: 'Reset',
    copier: 'Copy link',
    copie: 'Link copied',
    refusee: "Couldn't copy",
  },
  resultat: {
    mieux: (place) => ({ long: `Higher than ${rang(place)}:`, court: 'Higher' }),
    pareil: (place) => ({ long: `${rang(place)}, as in the race:`, court: 'Same' }),
    moins: { long: 'Lower:', court: 'Lower' },
    places: 'Finishing position',
    autre: 'other',
    vraiePlace: 'actual',
    pourquoi: 'Where the time was gained or lost',
    causesTitre: 'Seconds gained or lost, averaged over the simulations',
    causes: {
      pneus: { nom: 'Tyres', sens: 'fresher or more worn tyres than in the actual race, lap after lap' },
      arrets: { nom: 'Pit stops', sens: 'more or fewer stops, slower or faster than in the actual race' },
      rates: { nom: 'Slow stop', sens: 'time lost in the slow stop, removed or moved' },
      trafic: { nom: 'Traffic and battles', sens: 'time lost behind other cars, or gained in clear air' },
      neutralisations: { nom: 'Safety cars, red flags', sens: 'gaps wiped out behind the safety car or under a red flag' },
      penalites: { nom: 'Penalties', sens: 'seconds served at another stop, or added at the finish' },
    },
    gainMoyen: 'Average gain',
    lireLesBarres: (part) => `Right of the line is time gained, left is time lost. The grey line covers ${part} of simulations.`,
    tourPerdu: (dePlus, part) => `One ${dePlus ? 'more ' : ''}lap is lost in ${part} of simulations. `,
    tourRepris: (part) => `One lap is regained in ${part} of simulations. `,
    pasDeSecondes: 'These simulations count towards the position, but not towards the seconds.',
    tempsGagne: 'Time gained at the finish',
    gain: (moyenne, part, bas, haut) => (
      <>Time gained: <strong>{moyenne}&nbsp;s</strong> on average. In {part} of simulations, between {bas} and {haut}&nbsp;s.</>
    ),
    sansGain: 'The number of laps is no longer the same as in the actual race, so a gap in seconds would make no sense.',
    vraieCourse: 'The actual race',
    place: 'Position',
    nonClasse: 'not classified',
    derriere: 'Behind the winner',
    toursDeRetard: tours,
    arrets: (n) => (n > 1 ? 'Stops' : 'Stop'),
    auxTours: (arrets) => (arrets.length ? `lap ${arrets.join(', ')}` : 'none'),
    changez: 'Change the plan to see the finishing position and the time gained here, and further down where it comes from.',
  },
  ecart: {
    titre: 'Gap to',
    rival: 'Rival',
    finDuTour: (n) => `End of lap ${n}`,
    depart: 'Start',
    reel: 'Actual: ',
    vous: 'You: ',
    pasDeTemps: 'no time on this lap',
    egalite: 'level',
    devant: 'ahead',
    derriere: 'behind',
    courbe: (nom, rival, tour, ecart) => `Gap between ${nom} and ${rival}, lap by lap. At the end of lap ${tour}, actual race: ${ecart}.`,
    arret: 'stop',
    jusqua: (s) => `zone reaches ${s}${LIE}s`,
    legende: (part, coupee) =>
      `The thick line follows the same simulation as “You” on the circuit. On each lap, ${part} of simulations fall within the grey zone${coupee ? ', which is cut off at the edge of the chart' : ''}.`,
    legendeArret: "Where it says “stop”, one of the two has stopped and the other hasn't yet, and the line leaves the chart.",
  },

  fiabilite: () => import('./en-fiabilite.tsx').then((m) => m.textes),
  methode: () => import('./en-methode.tsx').then((m) => m.textes),
}
