import { DOCS } from '../adresse.ts'
import { EN_FRANCAIS, LIE, decimal, enLettres, entier, pourCent, signe } from './en-chiffres.ts'
import type { TextesFiabilite } from './fr-fiabilite.tsx'
import { majuscule } from './nombres.ts'

const points = (x: number) => `${signe(x)}${LIE}points`
const entre = (de: string, a: string) => `between ${de} and ${a}`
const plusDe = (x: string) => `It had to be above${LIE}${x}`

export const textes: TextesFiabilite = {
  titre: (total, remplies) => `${majuscule(enLettres(total))} conditions written before the test, ${enLettres(remplies)} met.`,
  essai: ({ transactions }) => `I tested my settings only once, on ${entier(Math.round(transactions / 1e6))} million transactions I had never opened.`,
  reserve: ({ fois }) =>
    `But it is the same simulated bank, ${enLettres(fois)} times the size. There is no guarantee these settings would hold in a bank whose customers behave differently.`,

  conditions: {
    titre: 'The conditions',
    lire: (niveau) =>
      `The white label gives the level to beat. The dot is what I measured, and the bar is its margin of error (${niveau}% interval): the whole bar has to be above the line.`,
    verdict: (sigle, remplie) => `${sigle}, ${remplie ? 'met' : 'not met'}`,
    C1: {
      nom: 'Detect almost as many networks as expected',
      detail: (prevu, perte) => `Based on the first bank, I expected ${decimal(prevu)}%. I accepted losing ${perte}${LIE}points.`,
      mesure: (x) => `${decimal(x)}% of networks`,
      marge: (de, a) => entre(decimal(de), `${decimal(a)}%`),
      seuil: (x) => plusDe(`${decimal(x)}%`),
    },
    C2: {
      nom: 'Do better than watching the most active accounts',
      detail: 'In share of networks detected, for the same number of cases.',
    },
    C3: {
      nom: 'Open about as many cases from one bank to the next',
      detail: (pour) => `Per ${entier(pour)} active accounts, in each period of the test.`,
      mesure: (x) => `${x.map(decimal).join(' and ')} cases`,
      marge: 'I did not calculate a margin of error',
      plafond: (x) => `It had to be below${LIE}${decimal(x)}`,
      plancher: (x) => `and above${LIE}${decimal(x)}`,
    },
    C4: {
      nom: 'Detect more collection patterns than Pass-\u2060through account alone',        // sans coupure au trait d'union
      detail: 'When several accounts pay a single one, for the same number of cases.',
    },
    ecart: { mesure: points, marge: (de, a) => entre(signe(de), signe(a)), seuil: (x) => plusDe(`${entier(x)}${LIE}points`) },
  },

  attente: {
    titre: 'What I expected',
    texte: (attendues) =>
      `Before the test, I predicted that ${enLettres(attendues)} conditions would be met and that one was uncertain, C3: the number of cases could shift from one bank to the other.`,
  },

  schemas: {
    titre: 'What these settings gain, and what they lose',
    total: ({ reseaux, vus, passage, ecart, de, a }, completes) =>
      `I compare them with Pass-through account alone, set to open the same number of cases. Overall, my settings detect ${entier(vus)}${LIE}networks out of ${entier(reseaux)}, compared with ${entier(passage)}: ${points(ecart)}, ${entre(signe(de), signe(a))}. But on complete laundering attempts alone, those whose payments all fall within the ten days studied, the difference is not demonstrated: ${points(completes.ecart)}, ${entre(signe(completes.de), signe(completes.a))}.`,
    texte: (gagnes, perdus, autres) =>
      `To the right of the line, my settings detect more attempts; to the left, they detect fewer. They gain on ${enLettres(gagnes)} laundering patterns and lose on ${enLettres(perdus)} others. For the remaining ${enLettres(autres)}, the difference is not demonstrated: its interval contains zero.`,
    repere: 'Pass-through account alone',
    ecart: points,
    marge: (de, a) => entre(signe(de), signe(a)),
    nonDemontre: 'not demonstrated',
    tentatives: (vues, passage, total) => `${entier(vues)} attempts detected out of ${entier(total)}, compared with ${entier(passage)}`,
  },

  utiles: {
    titre: (surDix) => `About ${enLettres(surDix)} case in ten is useful`,
    texte: ([premiere, ...test]) => {
      const part = ([utiles, dossiers]: [number, number]) => pourCent(utiles / dossiers, decimal)
      return `A case is useful when a laundering transaction is among those that triggered the alert. That is true of ${part(premiere)} of cases in the first bank, and of ${test.map(part).join(' then ')} in the test. The others are the price of monitoring.`
    },
    apres: 'I made this calculation after the test, so it carries no verdict.',
  },

  limites: {
    titre: 'What the test does not show',
    volume: ({ fois, ecart, exclus, volume }) =>
      `Every day, the test bank has ${enLettres(fois)} times the transactions of the first one, to within ${decimal(ecart)}%, and the same ${enLettres(exclus)} accounts are excluded. Both come from the same simulator. A stable number of cases was therefore very likely: it moved by only ${volume.map((x) => `${signe(x)}%`).join(' and ')}.`,
    portee: 'The test shows that my settings did not owe their result to chance in the first simulation. It does not show what they would do with other customers, or in a real bank.',
  },

  etude: {
    titre: 'Below-the-line testing',
    question: <>To find out whether a threshold is too high, you can review a few cases just below it. This is known as below-the-line testing. I worked out how many cases it takes.</>,
    /** La traduction de la phrase de conclusion de docs/sous-le-seuil/README.md. */
    conclusion: ({ relus, chances, collecte }) =>
      `Reviewing ${relus} cases just below the threshold is enough for Pass-through account, with at least an ${chances}% chance of reaching the right conclusion; for Collection, even ${collecte} are not enough, and for Dispersal the rule cannot recognise a good threshold.`,
    limite: <>So my rule only works for Pass-through account. <a href={`${DOCS}/sous-le-seuil/README.md`}>Read the study</a> {EN_FRANCAIS}</>,
  },

  liens: {
    titre: 'Check everything',
    liste: {
      protocole: <><a href={`${DOCS}/protocole.md`}>The protocol</a>, accepted before the test data was opened {EN_FRANCAIS}</>,
      resultats: <><a href={`${DOCS}/test/README.md`}>The raw results</a>, exactly as the calculation produced them {EN_FRANCAIS}</>,
      lecture: <><a href={`${DOCS}/test/lecture.md`}>My reading of them</a>, written afterwards {EN_FRANCAIS}</>,
    },
  },
}
