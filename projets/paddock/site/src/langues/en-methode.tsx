import { DEPOT, LICENCE, PROJET } from '../adresse.ts'
import { t } from '../langue.ts'
import type { TextesMethode } from './fr-methode.tsx'

export const textes: TextesMethode = {
  onglet: 'Method',
  titre: 'How a race is replayed',
  principe: {
    titre: 'The principle',
    depart: (
      <>
        The site starts from a driver's actual times, lap by lap, and changes only what depends on their strategy. If you keep their actual
        plan, you get exactly the actual race.
      </>
    ),
    avec: 'When you move a stop, the site recalculates every lap with:',
    elements: {
      pneus: "tyre wear, meaning the time lost with each lap of a tyre's life, measured on the laps of this race without traffic or incidents;",
      arrets: 'the time drivers really lost in the pits that day;',
      trafic: 'traffic, because a car that follows another closely is slower;',
      depassements: 'overtaking, which is easier or harder depending on the gap, the difference in pace and the length of the battle, based on actual overtakes in the other races;',
      neutralisations: 'safety cars, behind which the gaps disappear and only the place in the queue counts.',
    },
    tirages: (simulations, trentePourCent) => (
      <>
        None of these values is known exactly. So the site does the calculation {simulations} times, each time drawing the values at random around
        what was measured. “In {t.pourCent('30')} of simulations” means that it happened in {trentePourCent} of those {simulations} calculations.
      </>
    ),
  },
  donnees: {
    titre: 'The data',
    source: <>Lap times, tyres, stops and race control messages come from <a href="https://openf1.org">OpenF1</a>.</>,
    courses: (courses, saisons, modifiables) => ` The site has ${courses} from ${saisons.join(' and ')}, and you can change at least one driver in ${modifiables} of them.`,
    pilotes: (
      <>
        Some drivers can't be changed, for example because they retired, their tyres are unknown or their stop was for repairs. The reason is written
        under their name, in the list of drivers.
      </>
    ),
  },
  limites: {
    titre: 'The limits',
    liste: {
      rivaux: <><strong>The other drivers don't react.</strong> They keep their actual race, even when an earlier stop threatens them.</>,
      usure: (
        <>
          <strong>In the calculation, a tyre never falls off a cliff.</strong> It wears steadily, so the site refuses a stint much longer than those
          seen that day.
        </>
      ),
      unSeul: <><strong>You can only change one driver at a time.</strong> So you can't try a joint strategy for two team-mates.</>,
      relief: (
        <>
          <strong>The circuit is drawn without hills.</strong> The layout comes from actual positions, but it is drawn flat. At Suzuka, the bridge is
          raised only to show which part goes over the other.
        </>
      ),
      places: (
        <>
          <strong>Between two crossings of the line, the position of the cars is estimated.</strong> I know the time of each crossing and, within the
          lap, I assume that every car slows down and speeds up in the same places as on a fast lap.
        </>
      ),
      arrivee: (
        <>
          <strong>The finishing position hasn't been tested.</strong> The test ends a few laps after the pit stop. The results, good and bad, are on
          the <a href="/en/accuracy">Accuracy page</a>.
        </>
      ),
    },
  },
  suite: {
    titre: 'Going further',
    liste: {
      etude: <><a href={`${PROJET}/docs/rejeu/README.md`}>The full study</a>, with the choices and the mistakes (in French)</>,
      moteur: <><a href={`${PROJET}/src/paddock/rejeu`}>The reference model</a>, in Python</>,
      site: <><a href={`${PROJET}/site`}>The code of this site</a>, in TypeScript, checked against the Python model</>,
    },
  },
  mentions: {
    titre: 'Legal notice',
    liste: {
      editeur: <><strong>Publisher.</strong> Victor Bessaguet, as a private individual and with no commercial purpose.</>,
      contact: <><strong>Contact.</strong> Through <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      hebergeur: (
        <>
          <strong>Host.</strong> Vercel Inc., 440 N Barranca Avenue #4133, Covina, CA 91723, United States, <a href="https://vercel.com">vercel.com</a>.
        </>
      ),
      donnees: (
        <>
          <strong>Data.</strong> <a href="https://openf1.org">OpenF1</a>, under the <a href={LICENCE}>CC BY-NC-SA 4.0</a> licence. The data has been
          cleaned and reduced to what the replay uses. The race files on this site remain under the same licence.
        </>
      ),
      retrait: <><strong>Removal.</strong> A rights holder can ask for data to be removed through <a href={`${DEPOT}/issues`}>GitHub</a>.</>,
      viePrivee: <><strong>Privacy.</strong> No cookies and no audience measurement. Only your choice of theme is kept, in your browser.</>,
    },
  },
}
