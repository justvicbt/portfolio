import { DEPOT, LICENCE, PROJET } from '../adresse.ts'
import { t } from '../langue.ts'

/** La page Méthode. simulations : 1 000, écrit dans la langue. */
export const textes = {
  onglet: 'Méthode',
  titre: 'Comment une course est rejouée',
  principe: {
    titre: 'Le principe',
    depart: (
      <>
        Le site part des vrais temps d'un pilote, tour par tour, et ne change que ce qui dépend de sa stratégie. Si vous gardez son vrai plan,
        vous retrouvez donc exactement la vraie course.
      </>
    ),
    avec: 'Quand vous déplacez un arrêt, le site recalcule chaque tour avec :',
    elements: {
      pneus: "l'usure des pneus, c'est-à-dire le temps perdu à chaque tour de vie d'un pneu, mesuré sur les tours sans trafic ni incident de cette course ;",
      arrets: 'le temps que les pilotes ont vraiment perdu aux stands ce jour-là ;',
      trafic: "le trafic, parce qu'une voiture qui en suit une autre de près roule moins vite ;",
      depassements: "les dépassements, plus ou moins faciles selon l'écart, la différence de rythme et la durée du duel, d'après les vrais dépassements des autres courses ;",
      neutralisations: 'les voitures de sécurité, derrière lesquelles les écarts disparaissent et seule la place dans la file compte.',
    },
    tirages: (simulations: string, trentePourCent: string) => (
      <>
        Aucune de ces valeurs n'est connue exactement. Le site refait donc le calcul {simulations} fois, en tirant à chaque fois les valeurs au
        hasard autour de ce qui a été mesuré. « Dans {t.pourCent('30')} des simulations » veut dire que c'est arrivé dans {trentePourCent} de
        ces {simulations} calculs.
      </>
    ),
  },
  donnees: {
    titre: 'Les données',
    source: <>Les temps au tour, les pneus, les arrêts et les messages de la direction de course viennent d'<a href="https://openf1.org">OpenF1</a>.</>,
    courses: (courses: string, saisons: number[], modifiables: number) =>
      ` Le site contient ${courses} de ${saisons.join(' et ')}, et vous pouvez modifier au moins un pilote dans ${modifiables} d'entre elles.`,
    pilotes: (
      <>
        Certains pilotes ne sont pas modifiables, par exemple parce qu'ils ont abandonné, que leurs pneus sont inconnus ou que leur arrêt a été une
        réparation. La raison est écrite sous leur nom, dans la liste des pilotes.
      </>
    ),
  },
  limites: {
    titre: 'Les limites',
    liste: {
      rivaux: <><strong>Les autres pilotes ne réagissent pas.</strong> Ils gardent leur vraie course, même quand un arrêt avancé les menace.</>,
      usure: (
        <>
          <strong>Dans le calcul, un pneu ne s'effondre jamais.</strong> Il s'use de façon régulière, et le site refuse donc un relais bien plus long
          que ceux vus ce jour-là.
        </>
      ),
      unSeul: <><strong>On ne modifie qu'un pilote à la fois.</strong> Vous ne pouvez donc pas essayer une stratégie commune à deux coéquipiers.</>,
      relief: (
        <>
          <strong>La maquette n'a pas de relief.</strong> Le tracé vient des vraies positions, mais il est dessiné à plat. À Suzuka, le pont est surélevé
          seulement pour montrer quel passage est au-dessus.
        </>
      ),
      places: (
        <>
          <strong>Entre deux passages sur la ligne, la place des voitures est estimée.</strong> Je connais l'heure de chaque passage et,
          dans le tour, je suppose que chaque voiture ralentit et accélère aux mêmes endroits que lors d'un tour rapide.
        </>
      ),
      arrivee: (
        <>
          <strong>La place à l'arrivée n'a pas été testée.</strong> Le test se termine quelques tours après l'arrêt aux stands. Les résultats, bons et
          mauvais, sont sur la <a href="/fiabilite">page Fiabilité</a>.
        </>
      ),
    },
  },
  suite: {
    titre: 'Pour aller plus loin',
    liste: {
      etude: <><a href={`${PROJET}/docs/rejeu/README.md`}>L'étude complète</a>, avec les choix et les erreurs</>,
      moteur: <><a href={`${PROJET}/src/paddock/rejeu`}>Le moteur de référence</a>, en Python</>,
      site: <><a href={`${PROJET}/site`}>Le code de ce site</a>, en TypeScript, vérifié contre le moteur Python</>,
    },
  },
  mentions: {
    titre: 'Mentions',
    liste: {
      editeur: <><strong>Éditeur.</strong> Victor Bessaguet, à titre personnel et sans but commercial.</>,
      contact: <><strong>Contact.</strong> Par <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      hebergeur: (
        <>
          <strong>Hébergeur.</strong> Vercel Inc., 440 N Barranca Avenue #4133, Covina, CA 91723, États-Unis, <a href="https://vercel.com">vercel.com</a>.
        </>
      ),
      donnees: (
        <>
          <strong>Données.</strong> <a href="https://openf1.org">OpenF1</a>, sous licence <a href={LICENCE}>CC BY-NC-SA 4.0</a>. Elles ont été nettoyées
          et réduites à ce que le rejeu utilise. Les fichiers de courses de ce site restent sous la même licence.
        </>
      ),
      retrait: <><strong>Retrait.</strong> Un ayant droit peut demander le retrait de données par <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      viePrivee: <><strong>Vie privée.</strong> Pas de cookie ni de mesure d'audience. Seul le choix du thème est gardé, dans votre navigateur.</>,
    },
  },
}
export type TextesMethode = typeof textes
