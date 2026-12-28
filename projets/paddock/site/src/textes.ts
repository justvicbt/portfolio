import type { Gomme, Resultat } from './moteur/index.ts'

export const GOMMES: Record<Gomme, { nom: string; forme: string }> = {
  S: { nom: 'Tendre', forme: '▲' }, M: { nom: 'Médium', forme: '●' }, H: { nom: 'Dur', forme: '■' },
  I: { nom: 'Intermédiaire', forme: '◆' }, W: { nom: 'Pluie', forme: '▼' },
}

export const ETATS: Record<string, { nom: string; court: string; sens: string }> = {
  S: { nom: 'Safety car', court: 'SC', sens: 'une voiture de sécurité mène le peloton au ralenti, les écarts disparaissent.' },
  V: { nom: 'Voiture de sécurité virtuelle', court: 'VSC', sens: 'tout le monde ralentit et garde son écart.' },
  R: { nom: 'Drapeau rouge', court: 'Rouge', sens: 'course arrêtée. Les pneus se changent sans perdre de temps, et les écarts disparaissent.' },
}

const nombre = new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
export const decimal = (x: number) => nombre.format(x)
/** Avec son signe : « +4,2 », « −0,1 ». */
export const signe = (x: number) => (Math.abs(x) < 0.05 ? decimal(0) : `${x > 0 ? '+' : '−'}${decimal(Math.abs(x))}`)

/** Espace qui garde un nombre et son unité sur la même ligne. */
const LIE = '\u00a0'
export const secondes = (x: number) => `${decimal(x)}${LIE}s`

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

export const de = (nom: string) => (/^[aeioué]/i.test(nom) ? `d'${nom}` : `de ${nom}`)

const EN_LETTRES = ['', 'un tour', 'deux tours', 'trois tours', 'quatre tours', 'cinq tours']
export const tours = (n: number) => EN_LETTRES[n] ?? `${n} tours`

/** « avec un tour de retard au lieu de deux tours », « dans le même tour que le premier ». */
export function finitAvec(simule: number, reel: number): string {
  if (simule === 0) return `dans le même tour que le premier au lieu ${de(tours(reel))} de retard`
  return `avec ${tours(simule)} de retard${reel ? ` au lieu ${de(tours(reel))}` : ''}`
}

/** En dessous, une meilleure place est trop rare pour être la réponse : on donne la place la plus fréquente. */
const PART_UTILE = 0.1

/** La réponse, en une phrase. reelle : sa place dans la vraie course. */
export function phrase(nom: string, r: Resultat, reelle: number): string {
  const debut = `Si les autres n'avaient rien changé, ${nom} aurait fini`
  if (!r.gain) return `${debut} ${finitAvec(r.retard.simule, r.retard.reel)} dans ${pourcent(r.retard.part)} des simulations.`
  const vise = Math.max(reelle - 1, 1)
  const jusqua = (n: number) => [...r.places].reduce((s, [place, part]) => s + (place <= n ? part : 0), 0)
  const mieux = jusqua(vise)
  if (mieux >= PART_UTILE) return `${debut} ${rang(vise)}${jusqua(vise - 1) >= 0.005 ? ' ou mieux' : ''} dans ${pourcent(mieux)} des simulations.`
  const [place, part] = [...r.places].reduce((a, b) => (b[1] > a[1] ? b : a))
  return `${debut} ${rang(place)} dans ${pourcent(part)} des simulations.`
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
