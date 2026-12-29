import { PROJET } from '../adresse.ts'

/** La page Fiabilité. Aucun chiffre n'est écrit ici : ils arrivent déjà écrits dans la langue. « de » et « à » : les bornes d'un intervalle. */
export const textes = {
  onglet: 'Fiabilité',
  erreur: "Les mesures n'ont pas pu être lues. Rechargez la page.",
  chargement: 'Chargement des mesures',
  titre: 'Peut-on croire le rejeu ?',
  intro: (cas: number, conditions: string) => (
    <>
      J'ai caché au moteur de calcul la suite de {cas} vrais arrêts, puis je lui ai demandé de la prévoir. Il remplit
      les {conditions} conditions écrites avant le test, dont une de justesse. Cette page montre aussi où il se trompe.
    </>
  ),
  sommaire: 'Parties du dossier',
  niveaux: 'Cette page juge le moteur en général. Chaque course a en plus son propre niveau de confiance :',
  parties: {
    question: "Comment j'ai testé le moteur",
    verdict: 'Le résultat du test',
    versions: 'Une première version a échoué',
    defauts: 'Ce qui marche mal',
    silences: "Ce que je n'ai pas vérifié",
    confirmation: 'Le même test sur une nouvelle saison',
  },
  entre: (de: string, a: string) => `de ${de} à ${a}\u00a0%`,
  jusqua: (de: string, a: string) => `${de} à ${a}`,
  et: (annees: number[]) => annees.join(' et '),
  unitePlace: 'place',

  question: {
    cle: (tours: number) => `Un pilote vient de changer de pneus. Où sera-t-il ${tours} tours plus tard ?`,
    methode: (
      <>
        C'est la question que je pose au moteur, sur de vrais arrêts. Je lui cache tout ce que le pilote a fait ensuite, sauf ses pneus, puis je
        compare sa réponse à ce qui s'est vraiment passé. J'ai écrit les conditions de réussite avant le premier calcul, et je n'ai lancé le test
        qu'une fois.
      </>
    ),
    comparer: 'Pour savoir si le moteur apporte quelque chose, je le compare à deux calculs que tout le monde peut faire :',
    reperes: {
      simple: <>dans le <strong>repère simple</strong>, le pilote garde son rythme et perd le temps d'un arrêt ordinaire ;</>,
      autres: <>le <strong>repère des autres pilotes</strong> fait le même calcul, et ajoute le temps que les autres ont gagné après leur propre arrêt.</>,
    },
    conditions: (n: string) => `Les ${n} conditions`,
  },
  conditions: {
    C1: { nom: 'Se tromper de moins de secondes que le repère simple', seuil: "L'écart doit être sous zéro, marge d'erreur comprise." },
    C2: { nom: 'Donner une fourchette juste', seuil: (visee: string, min: string, max: string) => `Une fourchette annoncée à ${visee} doit contenir le vrai temps dans ${min} à ${max} des cas.` },
    C3: { nom: 'Ne pas se tromper de plus de places que le repère simple', seuil: (marge: string) => `Au plus ${marge} place de plus, marge d'erreur comprise.` },
    C4: { nom: 'Faire mieux que le repère des autres pilotes', seuil: "Sinon, le site doit dire que l'apport du modèle n'est pas démontré." },
  },
  tableau: { condition: 'Condition', mesure: 'Mesuré', marge: "Marge d'erreur", margeCourte: 'marge', resultat: 'Résultat', remplie: 'remplie', nonRemplie: 'non remplie' },
  couvertures: (visee: string, zone: string) =>
    `Part des vrais temps qui tombent dans la fourchette annoncée à ${visee}. La zone grise est la zone acceptée, ${zone}. Le trait fin est la marge d'erreur, quand elle est connue.`,

  verdict: {
    cle: (visee: string, mesure: string) => `Je visais ${visee}, j'ai mesuré ${mesure}.`,
    fourchette: (visee: string, mesure: string, zone: string, marge: string) => (
      <>
        Pour chaque arrêt, le moteur donne une fourchette, c'est-à-dire deux heures de passage entre lesquelles le pilote doit se trouver
        dans {visee} des cas. Il s'y trouvait dans {mesure} des cas. C'est dans la zone acceptée, {zone}, mais près du
        bord, et la marge d'erreur de cette mesure va {marge}.
      </>
    ),
    tous: 'Tous les arrêts',
    conditions: (n: string, annees: string) => `Les ${n} conditions, sur ${annees}`,
    lire: (
      <>
        Un écart négatif veut dire que le moteur se trompe moins que le repère. La marge d'erreur dit où tomberait la mesure, dans presque tous les cas,
        si l'on refaisait le test avec d'autres courses.
      </>
    ),
    reperes: 'Face aux deux repères',
    erreurs: (tours: number) => `De combien chacun se trompe, ${tours} tours après l'arrêt`,
    calcul: 'Calcul',
    temps: { nom: 'Erreur sur le temps', sens: 'la moitié des cas fait mieux' },
    place: { nom: 'Erreur sur la place', sens: 'en moyenne' },
    moteur: 'Le moteur',
    autres: 'Repère des autres pilotes',
    simple: 'Repère simple',
    avantage: (simple: string, autres: string) => (
      <>
        Face au repère simple, l'avantage est net, avec {simple} d'erreur en moins en moyenne. Face au repère des autres pilotes, il se
        vérifie aussi, mais il n'est que de {autres}.
      </>
    ),
  },
  versions: {
    echec: (cas: number, annees: string, visee: string, mesure: string, min: string) => (
      <>
        Le premier test portait sur {cas} arrêts de {annees}. La fourchette annoncée à {visee} ne contenait le vrai temps que
        dans {mesure} des cas, alors qu'il en fallait au moins {min}. Cette version était trop sûre d'elle, et <strong>elle a échoué</strong>.
      </>
    ),
    ensuite: 'Ce qui a changé ensuite',
    changements: {
      file: "Derrière la voiture de sécurité, une voiture ne se cale plus que sur celles qui sont dans le même tour qu'elle.",
      fourchette: 'La fourchette est plus large dans cette file, et sur les courses où une mesure est incertaine.',
      gommes: "Quand une gomme est mal mesurée, son usure est rapprochée de celle des autres courses, d'autant plus que la mesure est mauvaise.",
    },
    nouvellesCourses: (annees: string) => (
      <>
        Comme ces courses avaient servi à corriger le moteur, elles ne pouvaient plus servir à le juger. J'ai donc
        pris {annees}, que je n'avais jamais regardées, et j'ai testé les deux versions sur les mêmes arrêts.
      </>
    ),
    tableau: (annees: string) => `Les deux versions, sur ${annees}`,
    premiere: 'Première version',
    site: 'Version du site',
    ancienne: (dedans: number, requis: number) => (
      <>
        L'ancienne version échoue encore, de très peu, avec {dedans} arrêts dans la fourchette alors qu'il en fallait {requis}. La règle était fixée
        d'avance, donc je ne l'arrondis pas.
      </>
    ),
    nouvelle: (ecart: string, bas: string, haut: string) => (
      <>
        La nouvelle ne prévoit pas mieux le temps, puisque son erreur ne change que de {ecart} s, avec une marge de {bas} à {haut} s. Par contre, sa
        fourchette est plus juste, et c'est pour cela que je l'ai choisie.
      </>
    ),
  },
  defauts: {
    situations: { normale: 'Course normale', sc: 'Safety car ou drapeau rouge', vsc: 'Voiture de sécurité virtuelle (VSC)' },
    spa: (dedans: number, cas: number, sans: string, avec: string) => (
      <>
        Le vrai temps n'est dans la fourchette que pour {dedans} arrêts sur {cas}, et une averse ne l'explique qu'en
        partie. J'ai gardé cette course parce que je l'avais décidé avant le test. Sans elle, la mesure d'ensemble serait
        de {sans} au lieu de {avec}.
      </>
    ),
    vscTitre: 'Les voitures de sécurité virtuelles (VSC)',
    vsc: (mesure: string, cas: number) => (
      <>
        Sous VSC, tout le monde ralentit, mais pas pendant la même durée. Le moteur ne tombe juste que dans {mesure} des cas, et je
        n'ai que {cas} arrêts pour le mesurer. Ce défaut vient du test, qui cache au moteur le temps du pilote. Le site, lui, connaît ce temps.
      </>
    ),
    gainsTitre: 'Des gains un peu sous-estimés',
    gains: (tot: number, tard: number, typique: string, bas: string, haut: string) => (
      <>
        Quand le vrai temps sort de la fourchette, le pilote est arrivé plus tôt que prévu {tot} fois et plus tard {tard} fois. L'écart typique est
        de {typique}, avec une marge de {bas} à {haut}. Un arrêt rapporte donc un peu plus que ce que dit le site. Je ne l'ai pas corrigé, parce que
        changer le moteur après avoir vu le résultat fausserait le test.
      </>
    ),
    pires: (n: string) => `Les ${n} pires cas`,
    memeSens: 'Ils vont tous dans le même sens, avec un pilote qui arrive bien plus tard que prévu. ',
    incidents: (Incidents: string, n: string) => `${Incidents} sur ${n} viennent d'un arrêt raté, d'un accrochage ou d'une pénalité, que personne ne peut prévoir.`,
    erreurs: (n: string) => `Les ${n} plus grosses erreurs`,
    colonnes: { arret: 'Arrêt', retard: 'Retard sur la prévision', cause: "Ce qui s'est passé" },
    ou: (course: string, annee: number, tour: number) => `${course} ${annee}, tour ${tour}`,
    /** Une cause écrite à la main dans results/v2_validation_pires_causes.csv ; null : elle reste en français. */
    cause: (ecrite: string): string | null => ecrite,
  },
  silences: {
    voitures: (annee: number, arrets: string, mesure: string, marge: string, sans: string, avec: string) => (
      <>
        <strong>Ce que vaut le moteur pour les voitures de {annee}.</strong> Le règlement a changé, et le test porte sur les voitures d'avant.
        Sur les {arrets} de {annee}, la fourchette ne contient le vrai temps que dans {mesure} des cas, avec une marge
        d'erreur {marge}. C'est {sans} quand rien ne neutralise la course après l'arrêt, et {avec} dans le cas contraire. Comme ces courses ont servi à
        régler le moteur, ce n'est pas une validation. La <a href="#confirmation">confirmation</a> viendra des prochaines courses.
      </>
    ),
    rivaux: <><strong>Ce qu'auraient fait les rivaux.</strong> Ils gardent leur vraie course, alors qu'un rival menacé se serait peut-être arrêté plus tôt.</>,
    arrivee: (tours: number) => <><strong>La place à l'arrivée.</strong> Le test se termine {tours} tours après l'arrêt aux stands, et je n'ai rien mesuré plus loin.</>,
    pourcentages: (part: string) => (
      <>
        <strong>La justesse de chaque pourcentage.</strong> J'ai vérifié la place prévue, celle du milieu des simulations. Je n'ai pas vérifié qu'un
        résultat annoncé à {part} arrive vraiment aussi souvent.
      </>
    ),
    sc: (arrets: string) => <><strong>La réponse après une voiture de sécurité.</strong> Elle est bonne dans le test, mais sur {arrets} seulement.</>,
    publics: (
      <>
        <a href={`${PROJET}/docs/rejeu/protocole_v2.md`}>Le protocole écrit avant le test</a> et <a href={`${PROJET}/docs/rejeu/results/v2_validation_cas.csv`}>les
        résultats, arrêt par arrêt</a>, sont publics.
      </>
    ),
  },
  confirmation: {
    principe: (annee: number, arrets: number) => (
      <>
        Je refais le même test sur les courses de {annee}, avec le moteur tel qu'il est et sans aucun réglage pendant la saison. Je
        donnerai le verdict une seule fois, à {arrets} arrêts. <a href={`${PROJET}/docs/rejeu/protocole_${annee}.md`}>Le protocole</a> est écrit d'avance.
      </>
    ),
    aucune: (annee: number) => `Aucune course de ${annee} pour l'instant.`,
    avancement: (arrets: string, minimum: number, courses: string, verdict: boolean) => `${arrets} sur ${minimum}, dans ${courses}.${verdict ? '' : ' Pas encore de verdict.'}`,
    patience: (courses: number) => `Je publierai les chiffres à partir de ${courses} courses. Avant, leur marge d'erreur ne voudrait rien dire.`,
    cumul: 'Chiffres cumulés, sans verdict',
    verdict: 'Le verdict',
  },
}
export type TextesFiabilite = typeof textes
