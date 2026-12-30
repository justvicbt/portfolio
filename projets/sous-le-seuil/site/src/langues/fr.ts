import type { Langue } from '../adresse.ts'

const LIE = '\u00a0'
const entier = new Intl.NumberFormat('fr-FR')
const nombre = (n: number) => entier.format(n)
const compte = (n: number, un: string, plusieurs = `${un}s`) => `${nombre(n)}${LIE}${n > 1 ? plusieurs : un}`
const dossiers = (n: number) => compte(n, 'dossier')
const reseaux = (n: number) => compte(n, 'réseau', 'réseaux')
const dollars = (n: number) => (n >= 1e6 ? `${nombre(n / 1e6)}${LIE}M$` : `${nombre(n)}${LIE}$`)
const liste = new Intl.ListFormat('fr-FR')
const minuscule = (texte: string) => texte[0].toLowerCase() + texte.slice(1)

const FORMES: Record<string, string> = {
  'FAN-OUT': 'Un compte en paie plusieurs.',
  'FAN-IN': 'Plusieurs comptes en paient un seul.',
  'SCATTER-GATHER': "L'argent se disperse, puis se rassemble.",
  'GATHER-SCATTER': "L'argent se rassemble, puis se disperse.",
  CYCLE: "L'argent revient à son point de départ.",
  BIPARTITE: 'Un groupe de comptes en paie un autre.',
  STACK: 'Des paiements en couches successives.',
  RANDOM: "L'argent passe de compte en compte.",
}

/** Dans l'ordre du fichier de données. */
const SCENARIOS = [
  { nom: 'Montant élevé', texte: 'Signale un compte qui envoie une grosse somme en une seule fois.', unite: null },
  { nom: 'Dispersion', texte: 'Signale un compte qui paie beaucoup de comptes différents en 96 heures.', unite: 'comptes payés' },
  { nom: 'Collecte', texte: 'Signale un compte payé par beaucoup de comptes différents en 96 heures.', unite: 'payeurs' },
  { nom: 'Compte de passage', texte: `Signale un compte qui reçoit une somme et la renvoie, à 5${LIE}% près, dans les 96 heures.`, unite: null },
]

/** seuil null : le scénario est désactivé. */
const seuil = (scenario: number, valeur: number | null) => {
  if (valeur === null) return 'Désactivé'
  const { unite } = SCENARIOS[scenario]
  return unite ? `${nombre(valeur)}${LIE}${unite}` : dollars(valeur)
}

export const fr = {
  langue: 'fr' as Langue,
  cadre: {
    marque: 'Sous le seuil',
    simulee: 'Banque simulée, aucun compte réel',
    navigation: 'Pages',
    /** Dit dans l'autre langue. */
    autreLangue: 'English',
    pages: { regler: 'Régler', fiabilite: 'Fiabilité', methode: 'Méthode' },
    test: `J'ai testé mon réglage une seule fois, sur une autre banque simulée, quatre fois plus grande. Il y voit 52${LIE}% des réseaux, pour 54${LIE}% attendus.`,
    lireLeTest: 'Lire le test',
    donnees: "Données AMLworld (IBM), licence CDLA-Sharing-1.0. Les seuils ne sont pas des seuils réglementaires, et un dossier n'est pas une déclaration de soupçon.",
    mentions: 'Mentions et licence',
  },
  introuvable: {
    onglet: 'Page introuvable',
    titre: "Cette page n'existe pas.",
    texte: "L'adresse est peut-être mal écrite.",
    accueil: 'Régler les seuils',
  },
  /** Chargés avec leur page. */
  fiabilite: () => import('./fr-fiabilite.tsx').then((m) => m.textes),
  methode: () => import('./fr-methode.tsx').then((m) => m.textes),
  chargement: 'Chargement des données…',
  erreur: "Les données n'ont pas pu être chargées. Rechargez la page.",

  nombre,
  /** Le titre, en deux moitiés : ce que ça coûte, et ce qui passe. */
  titre: (parJour: number, passent: number, total: number): [string, string] => [
    `Vous ouvrez ${dossiers(parJour)} par jour,`,
    `et ${reseaux(passent)} sur ${total} ${passent > 1 ? 'passent' : 'passe'} quand même.`,
  ],
  utilite: (utiles: number, total: number) => {
    if (!total) return 'Tous les scénarios sont désactivés.'
    const part = Math.round((100 * utiles) / total)
    if (part > 1) return `${part} dossiers sur 100 mènent à du blanchiment${LIE}: ce sont les dossiers utiles. Les autres sont ouverts pour rien.`
    return `${part < 1 ? "Moins d'un" : 'Un'} dossier sur 100 mène à du blanchiment. Les autres sont ouverts pour rien.`
  },
  scenarios: SCENARIOS.map((s) => s.nom),
  choixScenario: 'Scénario affiché',
  explication: (scenario: number, parJour: number | null) =>
    `${SCENARIOS[scenario].texte} ${parJour === null ? 'Il est désactivé.' : `À lui seul, il ouvre ${dossiers(parJour)} par jour.`}`,
  retenu: "C'est le réglage que j'ai retenu.",
  revenir: 'Revenir à mon réglage',
  cherchez: ['Ce que vous cherchez.', 'Un dessin, un réseau de blanchiment.'],
  coute: ['Ce que ça coûte.', "Un carré, un dossier par jour, vif s'il est utile."],

  seuil,
  /** Le seuil sans son unité, sur l'axe. */
  cran: (scenario: number, valeur: number) => (SCENARIOS[scenario].unite ? nombre(valeur) : dollars(valeur)),
  jamaisLong: 'jamais signalés',
  jamaisCourt: 'jamais',
  ligne: (seuil: string, parJour: number, reseauxIci: number) => `${seuil}${LIE}: ${dossiers(parJour)} par jour, ${reseaux(reseauxIci)}`,
  ligneJamais: (n: number) => `Jamais signalés${LIE}: ${reseaux(n)}`,
  curseur: (scenario: number) => `Seuil de ${SCENARIOS[scenario].nom}`,
  baisser: "Baisser le seuil d'un cran",
  monter: "Monter le seuil d'un cran",
  sousLeSeuil: 'Sous le seuil, personne ne regarde.',
  personne: 'Ce scénario ne regarde personne.',
  disque: `Disque jaune${LIE}: vu par un autre scénario.`,
  plusBas: (gain: { reseaux: number; dossiers: number } | null) =>
    (gain
      ? `Un cran plus bas${LIE}: ${gain.reseaux ? `+${reseaux(gain.reseaux)}` : 'aucun réseau de plus'}, +${dossiers(gain.dossiers)} par jour.`
      : 'Vous êtes au cran le plus bas.'),
  jamais: (n: number) => `${n > 1 ? `Ces ${n} réseaux ne déclenchent` : 'Ce réseau ne déclenche'} jamais ce scénario, même au cran le plus bas.`,
  montrer: 'Montrer un réseau qui passe',
  tousVus: 'Aucun réseau ne passe.',

  reseaux: 'Les réseaux de blanchiment',
  reseau: (vu: boolean, comptes: number) => `Réseau ${vu ? 'vu' : 'qui passe'}, ${compte(comptes, 'compte')}`,
  fiche: {
    titre: (vu: boolean): string => (vu ? 'Ce réseau est vu' : 'Ce réseau passe'),
    fermer: 'Fermer',
    forme: (schema: string, tentatives: number) =>
      (tentatives > 1 ? `${tentatives} tentatives mêlées, surtout${LIE}: ${minuscule(FORMES[schema])}` : FORMES[schema]),
    chiffres: (comptes: number, paiements: number, montant: number) =>
      `${compte(comptes, 'compte')}, ${compte(paiements, 'paiement')}, ${dollars(montant)} en${LIE}tout.`,
    suite: `La suite, après le 10${LIE}septembre, n'est ni dessinée ni comptée.`,
    grosAvant: `Son plus gros paiement date d'avant le 5${LIE}septembre, quand les alertes n'ont pas encore commencé.`,
    morceaux: `Certains paiements ne se touchent pas${LIE}: le simulateur les range pourtant dans la même tentative.`,
    signale: (scenarios: number[]) => `Signalé par ${liste.format(scenarios.map((s) => SCENARIOS[s].nom))}.`,
    conseil: (scenario: number, valeur: number, parJour: number) =>
      `Le moins cher pour le voir${LIE}: ${SCENARIOS[scenario].nom} à ${seuil(scenario, valeur)}. Cela ouvre ${dossiers(parJour)} de plus par jour.`,
    impossible: 'Aucun des quatre scénarios ne peut le voir, même au cran le plus bas.',
    essayer: 'Essayer',
    autre: 'Un autre qui passe',
  },
}

export type Textes = typeof fr
