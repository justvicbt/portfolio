import { ARTICLE, CDLA, DEPOT, DOCS, PROJET, TEXTE_CDLA, TEXTE_OFL } from '../adresse.ts'
import { EN_FRANCAIS, LIE, enLettres, entier, pourCent } from './en-chiffres.ts'
import type { TextesMethode } from './fr-methode.tsx'

export const textes: TextesMethode = {
  titre: 'What the site calculates, and what it cannot see.',
  chapeau: 'There is no real bank here, and no real customer. Good settings on this data prove nothing for a real institution.',

  voir: {
    titre: 'What you are looking at',
    liste: (scenarios, jours, schemas) => [
      ['A scenario', `is a rule that flags an account when it crosses a threshold. There are ${enLettres(scenarios)}.`],
      ['A case', `is an account flagged at least once in ${enLettres(jours)} days, however many alerts it triggers.`],
      ['A useful case', 'is a case where a laundering transaction is among those that triggered the alert.'],
      ['A laundering attempt', `is a group of payments that the simulator created together to launder money, following one of its ${enLettres(schemas)} patterns.`],
      ['A network', 'brings together the attempts linked by shared accounts. That is what each drawing shows. It is detected if one of its payments contributed to an alert.'],
      [`The 96${LIE}hours`, 'are the period that Dispersal, Collection and Pass-through account look back over before each payment. This window slides, to the minute.'],
    ],
  },

  donnees: {
    titre: 'The data',
    source: ({ transactions, blanchiment }, kaggle) => (
      <>
        It is simulated by IBM for research: this is the HI-Small dataset from <a href={kaggle}>AMLworld</a>. It contains {entier(transactions)} transactions,
        of which {entier(blanchiment)} are laundering. Each one is labelled as laundering or not, which a real bank never knows.
      </>
    ),
    periode: (jours) =>
      `I use the period from 1 to 10${LIE}September 2022. The first four days fill the 96-hour windows, and the next ${enLettres(jours)} are measured.`,
  },

  angles: {
    titre: 'What these scenarios cannot see',
    finis: (s) => (
      <>
        <strong>Unfinished networks.</strong> With the settings I chose, {entier(s.passentEtContinuent)} of the {entier(s.passent)} networks that get through
        continue after 10{LIE}September. The settings detect {entier(s.finisVus)} of the {entier(s.finis)} finished networks ({pourCent(s.finisVus / s.finis)}), and {entier(s.autresVus)} of the other {entier(s.autres)} ({pourCent(s.autresVus / s.autres)}).
        There is no way to tell whether the unfinished ones would have been detected later.
      </>
    ),
    isole: ({ hors_tentative, blanchiment, test_hors_tentative: test }) => {
      const [vu, total] = [0, 1].map((i) => test.reduce((n, x) => n + x[i], 0))
      return (
        <>
          <strong>Isolated laundering.</strong> {entier(hors_tentative)} laundering transactions out of {entier(blanchiment)} ({pourCent(hors_tentative / blanchiment)})
          belong to no listed attempt, so they appear in no drawing. In the final test, {pourCent(1 - vu / total)} of this isolated laundering got through.
        </>
      )
    },
    exclus: ({ exclus, parti_des_exclus: [deChezEux, total] }, jours) => (
      <>
        <strong>The {entier(exclus)} very active accounts.</strong> They would trigger Dispersal, Collection and Pass-through account all the time, so I take them out
        of those scenarios. It is a real blind spot: {pourCent(deChezEux / total)} of the isolated laundering in the {enLettres(jours)} days measured is sent from these accounts.
      </>
    ),
    plafond: (
      <>
        <strong>Structuring, or sums split to stay under a limit.</strong> The simulator does not produce any. No scenario looks for it, and the site can say nothing about it.
      </>
    ),
    client: <><strong>The customer.</strong> The data gives no income, occupation or wealth. A real bank has to take them into account.</>,
  },

  pieges: {
    titre: 'The traps in the data',
    queue: ({ queue: [blanchi, total] }) => (
      <>
        <strong>The end of the simulation.</strong> After 10{LIE}September, ordinary activity almost stops, and what remains is mostly the tail end of the attempts: {entier(blanchi)} transactions
        out of {entier(total)} are laundering ({pourCent(blanchi / total)}). Keeping them would flatter the results, so I leave them out.
      </>
    ),
    paiement: ({ listees, hors_ach }) => (
      <>
        <strong>The payment method gives the answer away.</strong> {entier(listees - hors_ach)} of the {entier(listees)} transactions in the attempts use the same method, ACH,
        the US interbank transfer network. It is an artefact of the simulator. No scenario reads this field: that would be cheating.
      </>
    ),
    devises: ({ devises }) => (
      <>
        <strong>Currencies without exchange rates.</strong> The file mixes {enLettres(devises)} of them without giving their value. I derived it from the transfers between each currency
        and the dollar, from 1 to 4{LIE}September, and have not touched it since.
      </>
    ),
  },

  suite: {
    titre: 'Going further',
    liste: {
      schemas: <><a href={`${DOCS}/schemas/README.md`}>The eight laundering patterns</a>, measured and drawn {EN_FRANCAIS}</>,
      scenarios: <><a href={`${DOCS}/scenarios/README.md`}>The four scenarios</a>, and how I chose the settings {EN_FRANCAIS}</>,
      controle: <><a href={`${DOCS}/donnees/controle.md`}>The data checks</a>, against totals already published {EN_FRANCAIS}</>,
      code: <><a href={PROJET}>The code</a>, in Python for the calculations and in TypeScript for this site (documented in French)</>,
      article: <><a href={ARTICLE}>The original paper</a>, by Altman and colleagues</>,
    },
  },

  mentions: {
    titre: 'Legal notice and licence',
    liste: (kaggle) => ({
      editeur: <><strong>Publisher.</strong> Victor Bessaguet, as a private individual and with no commercial purpose.</>,
      contact: <><strong>Contact.</strong> Through <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      hebergeur: (
        <>
          <strong>Host.</strong> Vercel Inc., 440 N Barranca Avenue #4133, Covina, CA 91723, United States, <a href="https://vercel.com">vercel.com</a>.
        </>
      ),
      donnees: (
        <>
          <strong>Data.</strong> The networks drawn are a transformed extract of <a href={kaggle}>AMLworld</a> (IBM): the accounts no longer have numbers and the amounts
          are rounded. This extract is published under the same licence, <a href={CDLA}>CDLA-Sharing-1.0</a> (<a href={TEXTE_CDLA}>text included</a>).
        </>
      ),
      police: <><strong>Font.</strong> Archivo, under the SIL OFL 1.1 licence (<a href={TEXTE_OFL}>text included</a>).</>,
      retrait: <><strong>Removal.</strong> A rights holder can ask for data to be removed through <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      viePrivee: <><strong>Privacy.</strong> No cookies and no audience measurement. Your settings are kept only in the page address.</>,
    }),
  },
}
