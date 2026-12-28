import type { Gomme, Resultat } from './moteur/index.ts'
import type { EcartVous } from './piste.ts'

export const GOMMES: Record<Gomme, { nom: string; forme: string }> = {
  S: { nom: 'Tendre', forme: '▲' }, M: { nom: 'Médium', forme: '●' }, H: { nom: 'Dur', forme: '■' },
  I: { nom: 'Intermédiaire', forme: '◆' }, W: { nom: 'Pluie', forme: '▼' },
}

export const ETATS: Record<string, { nom: string; court: string; sens: string }> = {
  S: { nom: 'Safety car', court: 'SC', sens: 'une voiture de sécurité mène le peloton au ralenti, et les écarts disparaissent.' },
  V: { nom: 'Voiture de sécurité virtuelle', court: 'VSC', sens: 'tout le monde ralentit et garde son écart.' },
  R: { nom: 'Drapeau rouge', court: 'Rouge', sens: 'la course est arrêtée. On change de pneus sans perdre de temps, et les écarts disparaissent.' },
}

const nombre = new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
export const decimal = (x: number) => nombre.format(x)
/** Avec son signe : « +4,2 », « −0,1 ». */
export const signe = (x: number) => (Math.abs(x) < 0.05 ? decimal(0) : `${x > 0 ? '+' : '−'}${decimal(Math.abs(x))}`)

/** Espace qui garde un nombre et son unité sur la même ligne. */
const LIE = '\u00a0'
export const secondes = (x: number) => `${decimal(x)}${LIE}s`
export const entier = (n: number) => n.toLocaleString('fr-FR')

export function pourcent(part: number): string {
  if (part > 0 && part < 0.005) return `moins de 1${LIE}%`
  if (part < 1 && part > 0.995) return `plus de 99${LIE}%`
  return `${Math.round(part * 100)}${LIE}%`
}

export const rang = (n: number) => (n === 1 ? '1er' : `${n}e`)
export const pluriel = (n: number, mot: string) => `${n}${LIE}${mot}${n > 1 ? 's' : ''}`

/** OpenF1 écrit les noms sans accent. */
const ACCENTS: Record<string, string> = { Hulkenberg: 'Hülkenberg', Perez: 'Pérez', Camara: 'Câmara' }

/** « Lando NORRIS » donne « Norris ». */
export function famille(nom: string | null, code: string): string {
  const mots = nom?.split(' ').filter((m) => m.length > 1 && m === m.toUpperCase()) ?? []
  const lu = mots.map((m) => m[0] + m.slice(1).toLowerCase()).join(' ')
  return ACCENTS[lu] ?? (lu || code)
}

/** Remplace les codes des pilotes par leur nom : « décalé par BOR » donne « décalé par Bortoleto ». */
export const sansCodes = (texte: string, pilotes: { code: string; nom: string | null }[]) =>
  texte.replace(/\b[A-Z]{3}\b/g, (c) => famille(pilotes.find((p) => p.code === c)?.nom ?? null, c))

/**
 * Les raisons écrites par le Python et par le moteur, dites plus simplement. Celle qui n'est pas ici s'affiche telle quelle : une
 * raison nouvelle ne doit jamais empêcher de publier une course.
 */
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
  [/après enquête \((.+)\)/, 'après enquête pour $1'],
  [/yellow flag infringement/, 'drapeaux jaunes non respectés'],
  [/safety car infringement/, 'infraction sous safety car'],
]
export const enClair = (raison: string) => RAISONS.reduce((t, [ecrit, dit]) => t.replace(ecrit, dit), raison)

const liste = new Intl.ListFormat('fr-FR')
/** Pourquoi le classement officiel et les heures de passage ne donnent pas la même place. */
export const causeClassement = (cause: string, pilotes: { code: string; nom: string | null }[]) =>
  enClair(sansCodes(cause, pilotes))
    .replace(/^décalé par (.+)$/, (_, noms: string) => `à cause du reclassement ${liste.format(noms.split(', ').map(de))}`)
    .replace(/^(.+) : abandon, mais classé devant$/, (_, noms: string) =>
      (noms.includes(', ') ? `${liste.format(noms.split(', '))} ont abandonné, mais restent classés devant` : `${noms} a abandonné, mais reste classé devant`))

export const de = (nom: string) => (/^[aeioué]/i.test(nom) ? `d'${nom}` : `de ${nom}`)

const EN_LETTRES = ['zéro', 'un', 'deux', 'trois', 'quatre', 'cinq', 'six', 'sept', 'huit', 'neuf', 'dix']
export const enLettres = (n: number) => EN_LETTRES[n] ?? String(n)
export const tours = (n: number) => `${enLettres(n)} tour${n > 1 ? 's' : ''}`
export const majuscule = (t: string) => t[0].toUpperCase() + t.slice(1)

/** « avec un tour de retard au lieu de deux tours », « dans le même tour que le premier ». */
export function finitAvec(simule: number, reel: number): string {
  if (simule === 0) return `dans le même tour que le premier au lieu ${de(tours(reel))} de retard`
  return `avec ${tours(simule)} de retard${reel ? ` au lieu ${de(tours(reel))}` : ''}`
}

export const laPlace = (n: number) => `${n === 1 ? '1re' : `${n}e`} place`

/** Part des simulations où il finit mieux, pareil ou moins bien que dans la vraie course. */
export function issues(r: Pick<Resultat, 'places'>, reelle: number) {
  const part = (f: (place: number) => boolean) => [...r.places].reduce((s, [place, p]) => s + (f(place) ? p : 0), 0)
  return { mieux: part((n) => n < reelle), pareil: part((n) => n === reelle), moins: part((n) => n > reelle) }
}

/** En dessous, une issue n'est pas citée. */
const PART_CITEE = 0.01
/** À partir de là, garder sa place est la réponse. */
const PART_GARDE = 0.9

/** La réponse, en une phrase, toujours avec les deux côtés. reelle : sa place dans la vraie course. */
export function phrase(nom: string, r: Pick<Resultat, 'places'>, reelle: number): string {
  const debut = `Si les autres n'avaient rien changé, ${nom} aurait`
  const { mieux, pareil, moins } = issues(r, reelle)
  const garde = pareil >= PART_GARDE
  /** « , et … dans 4 % », ou rien si la part ne se cite pas. */
  const suite = (part: number, texte: string) => (part >= PART_CITEE ? `, et ${texte} dans ${pourcent(part)}` : '')
  if (reelle === 1) {
    return garde ? `${debut} gardé la 1re place dans ${pourcent(pareil)} des simulations${suite(moins, "l'aurait perdue")}.`
      : `${debut} perdu la 1re place dans ${pourcent(moins)} des simulations${suite(pareil, "l'aurait gardée")}.`
  }
  if (garde) {
    const deux = mieux >= PART_CITEE && moins >= PART_CITEE
    const reste = deux ? `, fait mieux dans ${pourcent(mieux)} et moins bien dans ${pourcent(moins)}` : suite(mieux, 'fait mieux') || suite(moins, 'fait moins bien')
    return `${debut} gardé sa ${laPlace(reelle)} dans ${pourcent(pareil)} des simulations${reste}.`
  }
  if (moins < PART_CITEE) return `${debut} fait mieux que ${rang(reelle)} dans ${pourcent(mieux)} des simulations${suite(pareil, 'gardé sa place')}.`
  if (mieux < PART_CITEE) return `${debut} fait moins bien que ${rang(reelle)} dans ${pourcent(moins)} des simulations${suite(pareil, 'gardé sa place')}.`
  return `${debut} fait mieux que ${rang(reelle)} dans ${pourcent(mieux)} des simulations, et moins bien dans ${pourcent(moins)}.`
}

/** Le tour perdu ou repris, quand c'est le cas de la majorité des simulations. */
export const phraseRetard = ({ gain, retard }: Pick<Resultat, 'gain' | 'retard'>) =>
  (gain ? null : `Il finit ${finitAvec(retard.simule, retard.reel)} dans ${pourcent(retard.part)} des simulations.`)

/** En dessous, les deux voitures sont à la même hauteur. */
const A_HAUTEUR_S = 0.3

/** Où en est « Vous » face au vrai pilote ; vide si l'écart ne se lit pas. */
export function phraseEcart(nom: string, e: EcartVous | null): string {
  if (!e) return ''
  if ('arrets' in e) {
    const n = Math.abs(e.arrets)
    return `Le vrai ${nom} a fait ${enLettres(n)} arrêt${n > 1 ? 's' : ''} ${e.arrets > 0 ? 'de plus' : 'de moins'}.`
  }
  const s = Math.abs(e.avance)
  return s < A_HAUTEUR_S ? `Vous êtes à hauteur du vrai ${nom}.` : `Vous avez ${secondes(s)} ${e.avance > 0 ? "d'avance" : 'de retard'} sur le vrai ${nom}.`
}

/** Pourquoi la maquette n'a rien à montrer d'un pilote qui n'a bouclé aucun tour. */
export const phraseSansTour = (nom: string, raison: string | null) =>
  (raison === 'abandon' ? `${nom} a abandonné au premier tour.` : raison ? `${nom} ${raison}.` : `${nom} n'a bouclé aucun tour.`)

/** Noir ou blanc : ce qui se lit le mieux sur cette couleur (rapport de contraste de WCAG). */
export function encreSur(couleur: string): { encre: '#000' | '#fff'; contraste: number } {
  const [r, v, b] = [0, 2, 4].map((i) => {
    const c = parseInt(couleur.slice(i, i + 2), 16) / 255
    return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
  })
  const lumiere = 0.2126 * r + 0.7152 * v + 0.0722 * b
  const [noir, blanc] = [(lumiere + 0.05) / 0.05, 1.05 / (lumiere + 0.05)]
  return noir >= blanc ? { encre: '#000', contraste: noir } : { encre: '#fff', contraste: blanc }
}

/** Arrondit des parts au dixième sans changer leur somme arrondie : ce qui est affiché s'additionne. */
export function arrondirEnsemble(parts: number[]): number[] {
  const dixiemes = parts.map((x) => x * 10)
  const bas = dixiemes.map(Math.floor)
  const manque = Math.round(dixiemes.reduce((s, x) => s + x, 0)) - bas.reduce((s, x) => s + x, 0)
  const ordre = [...dixiemes.keys()].sort((i, j) => dixiemes[j] - bas[j] - (dixiemes[i] - bas[i]))
  ordre.slice(0, manque).forEach((i) => bas[i]++)
  return bas.map((x) => x / 10)
}
