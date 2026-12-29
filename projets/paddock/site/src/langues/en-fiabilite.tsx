import { PROJET } from '../adresse.ts'
import type { TextesFiabilite } from './fr-fiabilite.tsx'

const CAUSES: [RegExp, string][] = [
  [/^Deuxième passage aux stands dès le tour suivant, puis une pénalité de (\d+) s à purger à l'arrêt$/, 'Second trip to the pits on the very next lap, then a $1 s stop-and-go penalty'],
  [/^Reparti de son premier arrêt avec une voiture dangereuse : un tour en (\d+) s avant de revenir aux stands$/, 'Left the first stop with an unsafe car, and took $1 s for one lap before returning to the pits'],
  [/^Le même incident, vu depuis le premier arrêt$/, 'The same incident, seen from the first stop'],
  [/^(\d+) s dans la voie des stands au lieu de (\d+)$/, '$1 s in the pit lane instead of $2'],
  [/^Accrochage avec Tsunoda, puis nouvel arrêt au tour (\d+)$/, 'Collision with Tsunoda, then another stop on lap $1'],
  [/^Deux pénalités de (\d+) s purgées pendant l'arrêt$/, 'Two $1 s penalties served during the stop'],
  [/^Trois tours lents, puis la safety car sort pendant le dixième tour$/, 'Three slow laps, then the safety car came out during the tenth lap'],
  [/^Pénalité de (\d+) s purgée pendant l'arrêt$/, '$1 s penalty served during the stop'],
]

export const textes: TextesFiabilite = {
  onglet: 'Accuracy',
  erreur: 'The measurements could not be read. Reload the page.',
  chargement: 'Loading the measurements',
  titre: 'Can you trust the replay?',
  intro: (cas, conditions) => (
    <>
      I took {cas} real stops, hid from the model what happened next, then asked it for a prediction. It meets the {conditions} conditions
      written before the test, one of them only just. This page also shows where it gets things wrong.
    </>
  ),
  sommaire: 'Parts of this page',
  niveaux: 'This page judges the model in general. Each race also has its own confidence level:',
  parties: {
    question: 'How I tested the model',
    verdict: 'The result of the test',
    versions: 'A first version failed',
    defauts: 'Where it goes wrong',
    silences: "What I didn't check",
    confirmation: 'The same test on a new season',
  },
  entre: (de, a) => `from ${de}% to ${a}%`,
  jusqua: (de, a) => `${de} to ${a}`,
  et: (annees) => annees.join(' and '),
  unitePlace: 'places',

  question: {
    cle: (tours) => `A driver has just changed tyres. Where will they be ${tours} laps later?`,
    methode: (
      <>
        That is the question I ask the model, on real stops. I hide from it everything the driver did next, except their tyres, then I compare its
        answer with what really happened. I wrote the conditions for success before the first calculation, and I ran the test only once.
      </>
    ),
    comparer: 'To find out whether the model adds anything, I compare it with two calculations that anyone can do:',
    reperes: {
      simple: <>in the <strong>simple baseline</strong>, the driver keeps the same pace and loses the time of an ordinary stop;</>,
      autres: <>the <strong>other drivers baseline</strong> does the same calculation, and adds the time the others gained after their own stop.</>,
    },
    conditions: (n) => `The ${n} conditions`,
  },
  conditions: {
    C1: { nom: 'Being wrong by fewer seconds than the simple baseline', seuil: 'The difference must be below zero, margin of error included.' },
    C2: { nom: 'Giving an accurate range', seuil: (visee, min, max) => `The ${visee} range must contain the actual time in ${min} to ${max} of cases.` },
    C3: { nom: 'Not being wrong by more places than the simple baseline', seuil: (marge) => `At most ${marge} places worse, margin of error included.` },
    C4: { nom: 'Doing better than the other drivers baseline', seuil: "Otherwise, the site must say that the model's contribution hasn't been demonstrated." },
  },
  tableau: { condition: 'Condition', mesure: 'Measured', marge: 'Margin of error', margeCourte: 'margin', resultat: 'Result', remplie: 'met', nonRemplie: 'not met' },
  couvertures: (visee, zone) =>
    `Share of actual times that fall within the ${visee} range. The grey zone is the accepted zone, ${zone}. The thin line is the margin of error, when it is known.`,

  verdict: {
    cle: (visee, mesure) => `I was aiming for ${visee} and measured ${mesure}.`,
    fourchette: (visee, mesure, zone, marge) => (
      <>
        For each stop, the model gives a range, that is, two times at the line between which the driver should be in {visee} of cases. They were there
        in {mesure} of cases. That is within the accepted zone, {zone}, but close to the edge, and the margin of error on this measurement
        runs {marge}.
      </>
    ),
    tous: 'All stops',
    conditions: (n, annees) => `The ${n} conditions, on ${annees}`,
    lire: (
      <>
        A negative difference means that the model is less wrong than the baseline. The margin of error says where the measurement would fall, in almost
        every case, if the test were run again on other races.
      </>
    ),
    reperes: 'Against the two baselines',
    erreurs: (tours) => `How wrong each one is, ${tours} laps after the stop`,
    calcul: 'Calculation',
    temps: { nom: 'Error in time', sens: 'half of the cases do better' },
    place: { nom: 'Error in places', sens: 'on average' },
    moteur: 'The model',
    autres: 'Other drivers baseline',
    simple: 'Simple baseline',
    avantage: (simple, autres) => (
      <>
        Against the simple baseline, the advantage is clear, with {simple} less error on average. Against the other drivers baseline, it still
        holds, but it is only {autres}.
      </>
    ),
  },
  versions: {
    echec: (cas, annees, visee, mesure, min) => (
      <>
        The first test covered {cas} stops from {annees}. The {visee} range contained the actual time in only {mesure} of cases, when at
        least {min} was needed. That version was too sure of itself, and <strong>it failed</strong>.
      </>
    ),
    ensuite: 'What changed next',
    changements: {
      file: 'Behind the safety car, a car now only queues behind cars that are on the same lap.',
      fourchette: 'The range is wider in that queue, and in races where a measurement is uncertain.',
      gommes: 'When a compound is poorly measured, its wear is brought closer to that of the other races, and the worse the measurement, the closer it gets.',
    },
    nouvellesCourses: (annees) => (
      <>
        Since those races had been used to correct the model, they could no longer be used to judge it. So I took {annees}, which I had never looked
        at, and I tested both versions on the same stops.
      </>
    ),
    tableau: (annees) => `Both versions, on ${annees}`,
    premiere: 'First version',
    site: 'Version on this site',
    ancienne: (dedans, requis) => (
      <>
        The old version still fails, but only just, with {dedans} stops within the range when {requis} were needed. The rule was set in advance, so I
        am not rounding it.
      </>
    ),
    nouvelle: (ecart, bas, haut) => (
      <>
        The new one doesn't predict the time any better, since its error only changes by {ecart} s, with a margin of {bas} to {haut} s. Its range is
        more accurate, though, and that is why I chose it.
      </>
    ),
  },
  defauts: {
    situations: { normale: 'Normal race', sc: 'Safety car or red flag', vsc: 'Virtual safety car (VSC)' },
    spa: (dedans, cas, sans, avec) => (
      <>
        The actual time is within the range for only {dedans} stops out of {cas}, and a shower explains only part of it. I kept this race because I had
        decided to before the test. Without it, the overall measurement would be {sans} instead of {avec}.
      </>
    ),
    vscTitre: 'Virtual safety cars (VSC)',
    vsc: (mesure, cas) => (
      <>
        Under a VSC, everyone slows down, but not for the same length of time. The model is right in only {mesure} of cases, and I only have {cas} stops
        to measure it. This flaw comes from the test, which hides the driver's time from the model. The site does know that time.
      </>
    ),
    gainsTitre: 'Gains slightly underestimated',
    gains: (tot, tard, typique, bas, haut) => (
      <>
        When the actual time falls outside the range, the driver arrived earlier than predicted {tot} times and later {tard} times. The typical gap
        is {typique}, with a margin of {bas} to {haut}. So a stop gains a little more than the site says. I haven't corrected this, because changing the
        model after seeing the result would distort the test.
      </>
    ),
    pires: (n) => `The ${n} worst cases`,
    memeSens: 'They all go the same way, with a driver arriving much later than predicted. ',
    incidents: (Incidents, n) => `${Incidents} out of ${n} come from a slow stop, a collision or a penalty, which nobody can predict.`,
    erreurs: (n) => `The ${n} biggest errors`,
    colonnes: { arret: 'Stop', retard: 'Behind the prediction', cause: 'What happened' },
    ou: (course, annee, tour) => `${course} ${annee}, lap ${tour}`,
    cause: (ecrite) => {
      const connue = CAUSES.find(([motif]) => motif.test(ecrite))
      return connue ? ecrite.replace(...connue) : null
    },
  },
  silences: {
    voitures: (annee, arrets, mesure, marge, sans, avec) => (
      <>
        <strong>How good the model is for {annee} cars.</strong> The rules changed, and the test covers the previous cars. On
        the {arrets} from {annee}, the range contains the actual time in only {mesure} of cases, with a margin of error {marge}. It is {sans} when
        nothing neutralises the race after the stop, and {avec} when something does. Since these races were used to tune the model, this is not a
        validation. <a href="#confirmation">Confirmation</a> will come from future races.
      </>
    ),
    rivaux: <><strong>What the rivals would have done.</strong> They keep their actual race, whereas a rival under threat might have stopped earlier.</>,
    arrivee: (tours) => <><strong>The finishing position.</strong> The test ends {tours} laps after the pit stop, and I measured nothing beyond that.</>,
    pourcentages: (part) => (
      <>
        <strong>The accuracy of each percentage.</strong> I checked the predicted position, the one in the middle of the simulations. I didn't check
        that a result given as {part} really happens that often.
      </>
    ),
    sc: (arrets) => <><strong>The answer after a safety car.</strong> It is good in the test, but on only {arrets}.</>,
    publics: (
      <>
        <a href={`${PROJET}/docs/rejeu/protocole_v2.md`}>The protocol written before the test</a> and <a href={`${PROJET}/docs/rejeu/results/v2_validation_cas.csv`}>the
        results, stop by stop</a>, are public (in French).
      </>
    ),
  },
  confirmation: {
    principe: (annee, arrets) => (
      <>
        I am running the same test on the {annee} races, with the model as it is and no tuning during the season. I will give the verdict only once,
        at {arrets} stops. <a href={`${PROJET}/docs/rejeu/protocole_${annee}.md`}>The protocol</a> (in French) is written in advance.
      </>
    ),
    aucune: (annee) => `No ${annee} race so far.`,
    avancement: (arrets, minimum, courses, verdict) => `${arrets} out of ${minimum}, in ${courses}.${verdict ? '' : ' No verdict yet.'}`,
    patience: (courses) => `I will publish the figures from ${courses} races onwards. Before that, their margin of error would mean nothing.`,
    cumul: 'Cumulative figures, without a verdict',
    verdict: 'The verdict',
  },
}
