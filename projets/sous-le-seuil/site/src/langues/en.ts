import type { Textes } from './fr.ts'

const LIE = '\u00a0'
const format = new Intl.NumberFormat('en-GB')
const nombre = (n: number) => format.format(n)
const compte = (n: number, un: string) => `${nombre(n)}${LIE}${un}${n === 1 ? '' : 's'}`
const cases = (n: number) => compte(n, 'case')
const networks = (n: number) => compte(n, 'network')
const dollars = (n: number) => (n >= 1e6 ? `$${nombre(n / 1e6)}M` : `$${nombre(n)}`)
const liste = new Intl.ListFormat('en-GB')
const minuscule = (texte: string) => texte[0].toLowerCase() + texte.slice(1)

const FORMES: Record<string, string> = {
  'FAN-OUT': 'One account pays several others.',
  'FAN-IN': 'Several accounts pay a single one.',
  'SCATTER-GATHER': 'The money scatters, then gathers.',
  'GATHER-SCATTER': 'The money gathers, then scatters.',
  CYCLE: 'The money comes back to where it started.',
  BIPARTITE: 'One group of accounts pays another.',
  STACK: 'Payments in successive layers.',
  RANDOM: 'The money moves from account to account.',
}

/** Dans l'ordre du fichier de données. */
const SCENARIOS = [
  { nom: 'Large amount', texte: 'Flags an account that sends a large sum in a single payment.', unite: null },
  { nom: 'Dispersal', texte: `Flags an account that pays many different accounts within 96${LIE}hours.`, unite: 'recipients' },
  { nom: 'Collection', texte: `Flags an account paid by many different accounts within 96${LIE}hours.`, unite: 'payers' },
  { nom: 'Pass-through account', texte: `Flags an account that receives a sum and sends it on, give or take 5%, within 96${LIE}hours.`, unite: null },
]

const seuil = (scenario: number, valeur: number | null) => {
  if (valeur === null) return 'Off'
  const { unite } = SCENARIOS[scenario]
  return unite ? `${nombre(valeur)}${LIE}${unite}` : dollars(valeur)
}

export const en: Textes = {
  langue: 'en',
  cadre: {
    marque: 'Sous le seuil',
    simulee: 'Simulated bank, no real accounts',
    navigation: 'Pages',
    autreLangue: 'Français',
    pages: { regler: 'Tune', fiabilite: 'Reliability', methode: 'Method' },
    test: 'I tested my settings only once, on another simulated bank four times the size. They detect 52% of the networks there, against 54% expected.',
    lireLeTest: 'Read about the test',
    donnees: 'AMLworld data (IBM), CDLA-Sharing-1.0 licence. The thresholds are not regulatory thresholds, and a case is not a suspicious activity report. “Sous le seuil” is French for “below the threshold”.',
    mentions: 'Legal notice and licence',
  },
  introuvable: {
    onglet: 'Page not found',
    titre: "This page doesn't exist.",
    texte: 'The address may be misspelt.',
    accueil: 'Tune the thresholds',
  },
  fiabilite: () => import('./en-fiabilite.tsx').then((m) => m.textes),
  methode: () => import('./en-methode.tsx').then((m) => m.textes),
  chargement: 'Loading the data…',
  erreur: "The data couldn't be loaded. Reload the page.",

  nombre,
  titre: (parJour, passent, total) => [
    `You open ${cases(parJour)} a day,`,
    `and ${passent} of ${total} networks still ${passent === 1 ? 'gets' : 'get'} through.`,
  ],
  utilite: (utiles, total) => {
    if (!total) return 'All the scenarios are off.'
    const part = Math.round((100 * utiles) / total)
    if (part > 1) return `${part} cases in 100 lead to money laundering: these are the useful cases. The others are opened for nothing.`
    return `${part < 1 ? 'Fewer than one case' : 'One case'} in 100 leads to money laundering. The others are opened for nothing.`
  },
  scenarios: SCENARIOS.map((s) => s.nom),
  choixScenario: 'Scenario shown',
  explication: (scenario, parJour) => `${SCENARIOS[scenario].texte} ${parJour === null ? 'It is off.' : `On its own, it opens ${cases(parJour)} a day.`}`,
  retenu: 'These are the settings I chose.',
  revenir: 'Back to my settings',
  cherchez: ["What you're looking for.", 'One drawing, one laundering network.'],
  coute: ['What it costs.', 'One square, one case a day, bold if it is useful.'],

  seuil,
  cran: (scenario, valeur) => (SCENARIOS[scenario].unite ? nombre(valeur) : dollars(valeur)),
  jamaisLong: 'never flagged',
  jamaisCourt: 'never',
  ligne: (seuil, parJour, reseauxIci) => `${seuil}: ${cases(parJour)} a day, ${networks(reseauxIci)}`,
  ligneJamais: (n) => `Never flagged: ${networks(n)}`,
  curseur: (scenario) => `${SCENARIOS[scenario].nom} threshold`,
  baisser: 'Lower the threshold one step',
  monter: 'Raise the threshold one step',
  sousLeSeuil: 'Below the threshold, nobody is looking.',
  personne: 'This scenario watches nobody.',
  disque: 'Yellow disc: detected by another scenario.',
  plusBas: (gain) =>
    (gain
      ? `One step lower: ${gain.reseaux ? `+${networks(gain.reseaux)}` : 'no extra networks'}, +${cases(gain.dossiers)} a day.`
      : 'You are at the lowest step.'),
  jamais: (n) => `${n > 1 ? `These ${n} networks never trigger` : 'This network never triggers'} this scenario, even at the lowest step.`,
  montrer: 'Show a network that gets through',
  tousVus: 'No network gets through.',

  reseaux: 'The laundering networks',
  reseau: (vu, comptes) => `Network that ${vu ? 'is detected' : 'gets through'}, ${compte(comptes, 'account')}`,
  fiche: {
    titre: (vu) => (vu ? 'This network is detected' : 'This network gets through'),
    fermer: 'Close',
    forme: (schema, tentatives) => (tentatives > 1 ? `${tentatives} linked laundering attempts, mainly: ${minuscule(FORMES[schema])}` : FORMES[schema]),
    chiffres: (comptes, paiements, montant) => `${compte(comptes, 'account')}, ${compte(paiements, 'payment')}, ${dollars(montant)} in${LIE}total.`,
    suite: `What happens after 10${LIE}September is neither drawn nor counted.`,
    grosAvant: `Its largest payment was made before 5${LIE}September, when alerts had not yet started.`,
    morceaux: "Some of the payments don't connect, yet the simulator puts them in the same attempt.",
    signale: (scenarios) => `Flagged by ${liste.format(scenarios.map((s) => SCENARIOS[s].nom))}.`,
    conseil: (scenario, valeur, parJour) =>
      `The cheapest way to detect it: ${SCENARIOS[scenario].nom} at ${seuil(scenario, valeur)}. That opens ${nombre(parJour)}${LIE}more ${parJour === 1 ? 'case' : 'cases'} a day.`,
    impossible: 'None of the four scenarios can detect it, even at the lowest step.',
    essayer: 'Try it',
    autre: 'Another one that gets through',
  },
}
