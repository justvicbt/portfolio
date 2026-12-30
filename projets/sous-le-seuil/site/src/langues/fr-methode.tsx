import { DEPOT, DOCS, PROJET } from '../adresse.ts'
import type { Mesures } from '../mesures.ts'
import { LIE, enLettres, entier, pourCent } from './fr-chiffres.ts'

const ARTICLE = 'https://arxiv.org/abs/2306.16424'
const CDLA = 'https://cdla.dev/sharing-1-0/'
/** Posés à côté des fichiers qu'ils couvrent. */
const TEXTE_CDLA = '/donnees/LICENCE-CDLA-Sharing-1.0.txt'
const TEXTE_OFL = '/LICENCE-Archivo-OFL.txt'

/** Au réglage retenu. Un réseau est fini si aucune de ses tentatives ne continue après la période étudiée. */
export interface Suites { passent: number; passentEtContinuent: number; finis: number; finisVus: number; autres: number; autresVus: number }

export const textes = {
  titre: 'Ce que le site calcule, et ce qu\'il ne peut pas voir.',
  chapeau: "Aucune vraie banque ici, et aucun vrai client. Un bon réglage sur ces données ne prouve rien pour un vrai établissement.",

  voir: {
    titre: 'Ce que vous voyez',
    liste: (scenarios: number, jours: number, schemas: number): [string, string][] => [
      ['Un scénario', `est une règle qui signale un compte quand il dépasse un seuil. Il y en a ${enLettres(scenarios)}.`],
      ['Un dossier', `est un compte signalé au moins une fois en ${enLettres(jours)} jours, quel que soit le nombre d'alertes.`],
      ['Un dossier utile', "est un dossier où une transaction de blanchiment fait partie de celles qui ont déclenché l'alerte."],
      ['Une tentative', `est un groupe de paiements que le simulateur a créés ensemble pour blanchir de l'argent, selon l'un de ses ${enLettres(schemas)} schémas.`],
      ['Un réseau', "réunit les tentatives reliées par des comptes communs. C'est ce que montre chaque dessin. Il est vu si l'un de ses paiements a contribué à une alerte."],
      [`Les 96${LIE}heures`, "sont la durée que regardent Dispersion, Collecte et Compte de passage avant chaque paiement. Cette fenêtre glisse, à la minute près."],
    ],
  },

  donnees: {
    titre: 'Les données',
    source: ({ transactions, blanchiment }: Mesures['donnees'], kaggle: string) => (
      <>
        Elles sont simulées par IBM pour la recherche{LIE}: c'est le jeu HI-Small d'<a href={kaggle}>AMLworld</a>. Il contient {entier(transactions)} transactions,
        dont {entier(blanchiment)} de blanchiment. Chacune dit si elle relève du blanchiment, ce qu'une vraie banque ne sait jamais.
      </>
    ),
    periode: (jours: number) =>
      `J'utilise la période du 1er au 10 septembre 2022. Les quatre premiers jours remplissent les fenêtres de 96${LIE}heures, et les ${enLettres(jours)} suivants sont mesurés.`,
  },

  angles: {
    titre: 'Ce que ces scénarios ne peuvent pas voir',
    finis: (s: Suites) => (
      <>
        <strong>Les réseaux qui ne sont pas finis.</strong> Au réglage retenu, {entier(s.passentEtContinuent)} des {entier(s.passent)} réseaux qui passent
        continuent après le 10 septembre. Le réglage voit {entier(s.finisVus)} des {entier(s.finis)} réseaux finis ({pourCent(s.finisVus / s.finis)}), et {entier(s.autresVus)} des {entier(s.autres)} autres
        ({pourCent(s.autresVus / s.autres)}). Rien ne dit que ces derniers seraient vus plus tard.
      </>
    ),
    isole: ({ hors_tentative, blanchiment, test_hors_tentative: test }: Mesures['donnees']) => {
      const [vu, total] = [0, 1].map((i) => test.reduce((n, x) => n + x[i], 0))
      return (
        <>
          <strong>Le blanchiment isolé.</strong> {entier(hors_tentative)} transactions de blanchiment sur {entier(blanchiment)} ({pourCent(hors_tentative / blanchiment)})
          n'appartiennent à aucune tentative listée, donc à aucun dessin. Au test final, le réglage en a laissé passer {pourCent(1 - vu / total)}.
        </>
      )
    },
    exclus: ({ exclus, parti_des_exclus: [deChezEux, total] }: Mesures['donnees']) => (
      <>
        <strong>Les {entier(exclus)} comptes très actifs.</strong> Ils déclencheraient Dispersion, Collecte et Compte de passage en permanence, donc je les en retire.
        C'est un vrai angle mort{LIE}: {pourCent(deChezEux / total)} du blanchiment isolé part de chez eux.
      </>
    ),
    plafond: (
      <>
        <strong>Les sommes découpées pour rester sous un plafond.</strong> Le simulateur n'en fabrique pas. Aucun scénario ne les cherche, et le site ne peut rien en dire.
      </>
    ),
    client: <><strong>Le client.</strong> Les données ne donnent ni revenus, ni métier, ni patrimoine. Une vraie banque doit en tenir compte.</>,
  },

  pieges: {
    titre: 'Les pièges des données',
    queue: ({ queue: [blanchi, total] }: Mesures['donnees']) => (
      <>
        <strong>La fin de la simulation.</strong> Après le 10 septembre, l'activité ordinaire s'arrête presque et il reste surtout la fin des tentatives{LIE}: {entier(blanchi)} transactions
        sur {entier(total)} sont du blanchiment ({pourCent(blanchi / total)}). Les garder flatterait les résultats, donc je les écarte.
      </>
    ),
    paiement: ({ listees, hors_ach }: Mesures['donnees']) => (
      <>
        <strong>Le mode de paiement trahit la réponse.</strong> {entier(listees - hors_ach)} des {entier(listees)} transactions des tentatives passent par le même mode, ACH,
        le réseau de virements entre banques américaines. C'est un effet du simulateur. Aucun scénario ne lit ce champ{LIE}: ce serait tricher.
      </>
    ),
    devises: ({ devises }: Mesures['donnees']) => (
      <>
        <strong>Des devises sans taux.</strong> Le fichier en mélange {enLettres(devises)} sans donner leur valeur. Je l'ai déduite des virements entre chaque devise et le dollar,
        du 1er au 4 septembre, puis je n'y ai plus touché.
      </>
    ),
  },

  suite: {
    titre: 'Pour aller plus loin',
    liste: {
      schemas: <><a href={`${DOCS}/schemas/README.md`}>Les huit schémas de blanchiment</a>, mesurés et dessinés</>,
      scenarios: <><a href={`${DOCS}/scenarios/README.md`}>Les quatre scénarios</a>, et comment j'ai choisi le réglage</>,
      controle: <><a href={`${DOCS}/donnees/controle.md`}>Le contrôle des données</a>, comparées à des totaux déjà publiés</>,
      code: <><a href={PROJET}>Le code</a>, en Python pour les calculs et en TypeScript pour ce site</>,
      article: <><a href={ARTICLE}>L'article d'origine</a>, par Altman et ses collègues, en anglais</>,
    },
  },

  mentions: {
    titre: 'Mentions et licence',
    liste: (kaggle: string) => ({
      editeur: <><strong>Éditeur.</strong> Victor Bessaguet, à titre personnel et sans but commercial.</>,
      contact: <><strong>Contact.</strong> Par <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      hebergeur: (
        <>
          <strong>Hébergeur.</strong> Vercel Inc., 440 N Barranca Avenue #4133, Covina, CA 91723, États-Unis, <a href="https://vercel.com">vercel.com</a>.
        </>
      ),
      donnees: (
        <>
          <strong>Données.</strong> Les réseaux dessinés sont un extrait transformé d'<a href={kaggle}>AMLworld</a> (IBM){LIE}: les comptes n'ont plus de numéro et les montants
          sont arrondis. Cet extrait est publié sous la même licence, <a href={CDLA}>CDLA-Sharing-1.0</a> (<a href={TEXTE_CDLA}>texte joint</a>).
        </>
      ),
      police: <><strong>Police.</strong> Archivo, sous licence SIL OFL 1.1 (<a href={TEXTE_OFL}>texte joint</a>).</>,
      retrait: <><strong>Retrait.</strong> Un ayant droit peut demander le retrait de données par <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      viePrivee: <><strong>Vie privée.</strong> Pas de cookie ni de mesure d'audience. Votre réglage n'est gardé que dans l'adresse de la page.</>,
    }),
  },
}
export type TextesMethode = typeof textes
