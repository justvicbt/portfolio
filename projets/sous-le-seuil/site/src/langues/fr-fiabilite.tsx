import { DOCS } from '../adresse.ts'
import type { Mesures } from '../mesures.ts'
import { LIE, decimal, enLettres, entier, pourCent, signe } from './fr-chiffres.ts'
import { majuscule } from './nombres.ts'

const points = (x: number) => `${signe(x)}${LIE}point${Math.abs(x) < 2 ? '' : 's'}`
const entre = (de: string, a: string) => `entre ${de} et ${a}`
const plusDe = (x: string) => `Il fallait plus de${LIE}${x}`

/** La page Fiabilité. Aucun chiffre n'est écrit ici : ils viennent tous de mesures.json. */
export const textes = {
  titre: (total: number, remplies: number) => `${majuscule(enLettres(total))} conditions écrites avant le test, ${enLettres(remplies)} remplies.`,
  essai: ({ transactions }: Mesures['banque']) =>
    `J'ai testé mon réglage une seule fois, sur ${entier(Math.round(transactions / 1e6))} millions de transactions que je n'avais jamais ouvertes.`,
  reserve: ({ fois }: Mesures['banque']) =>
    `Mais c'est la même banque simulée, en ${enLettres(fois)} fois plus grand. Rien ne dit que le réglage tiendrait dans une banque où les clients se comportent autrement.`,

  conditions: {
    titre: 'Les conditions',
    lire: (niveau: number) =>
      `L'étiquette blanche dit ce qu'il fallait dépasser. Le point est ce que j'ai mesuré, et le trait sa marge d'erreur (intervalle à ${niveau}${LIE}%)${LIE}: il doit être entier au-dessus de la ligne.`,
    verdict: (sigle: string, remplie: boolean) => `${sigle}, ${remplie ? 'remplie' : 'non remplie'}`,
    C1: {
      nom: 'Voir presque autant de réseaux que prévu',
      detail: (prevu: number, perte: number) => `La première banque en laissait attendre ${decimal(prevu)}${LIE}%. J'acceptais d'en perdre ${perte}${LIE}points.`,
      mesure: (x: number) => `${decimal(x)}${LIE}% des réseaux`,
      marge: (de: number, a: number) => entre(decimal(de), `${decimal(a)}${LIE}%`),
      seuil: (x: number) => plusDe(`${decimal(x)}${LIE}%`),
    },
    C2: {
      nom: "Faire mieux que surveiller les comptes les plus actifs",
      detail: 'En part de réseaux vus, avec le même nombre de dossiers.',
    },
    C3: {
      nom: "Ouvrir à peu près autant de dossiers d'une banque à l'autre",
      detail: (pour: number) => `Pour ${entier(pour)} comptes actifs, dans chacune des périodes du test.`,
      mesure: (x: number[]) => `${x.map(decimal).join(' et ')} dossiers`,
      marge: "Je n'ai pas calculé de marge d'erreur",
      plafond: (x: number) => `Il fallait moins de${LIE}${decimal(x)}`,
      plancher: (x: number) => `et plus de${LIE}${decimal(x)}`,
    },
    C4: {
      nom: 'Voir plus de collectes que Compte de passage seul',
      detail: 'Quand plusieurs comptes en paient un seul, avec le même nombre de dossiers.',
    },
    ecart: { mesure: points, marge: (de: number, a: number) => entre(signe(de), signe(a)), seuil: (x: number) => plusDe(`${entier(x)}${LIE}point`) },
  },

  attente: {
    titre: "Ce que j'attendais",
    texte: (attendues: number) =>
      `Avant le test, j'annonçais ${enLettres(attendues)} conditions remplies et une incertaine, C3${LIE}: le nombre de dossiers pouvait bouger d'une banque à l'autre.`,
  },

  schemas: {
    titre: "Ce que ce réglage gagne, et ce qu'il perd",
    total: ({ reseaux, vus, passage, ecart, de, a }: Mesures['total'], completes: Mesures['completes']) =>
      `Je le compare à Compte de passage seul, réglé pour ouvrir autant de dossiers. Au total, mon réglage voit ${entier(vus)}${LIE}réseaux sur ${entier(reseaux)}, au lieu de ${entier(passage)}${LIE}: ${points(ecart)}, ${entre(signe(de), signe(a))}. Mais sur les seules tentatives complètes, dont tous les paiements tombent dans les dix jours étudiés, l'écart n'est pas démontré${LIE}: ${points(completes.ecart)}, ${entre(signe(completes.de), signe(completes.a))}.`,
    texte: (gagnes: number, perdus: number, autres: number) =>
      `À droite de la ligne, mon réglage voit plus de tentatives, et à gauche il en voit moins. Il gagne sur ${enLettres(gagnes)} schémas de blanchiment et perd sur ${enLettres(perdus)} autres. Pour les ${enLettres(autres)} derniers, l'écart n'est pas démontré${LIE}: son intervalle contient zéro.`,
    repere: 'Compte de passage seul',
    ecart: points,
    marge: (de: number, a: number) => entre(signe(de), signe(a)),
    nonDemontre: 'non démontré',
    tentatives: (vues: number, passage: number, total: number) => `${entier(vues)} tentatives vues sur ${entier(total)}, au lieu de ${entier(passage)}`,
  },

  utiles: {
    titre: (surDix: number) => `Environ ${enLettres(surDix)} dossier sur dix est utile`,
    texte: ([premiere, ...test]: [number, number][]) => {
      const part = ([utiles, dossiers]: [number, number]) => pourCent(utiles / dossiers, decimal)
      return `Un dossier est utile quand une transaction de blanchiment fait partie de celles qui ont déclenché l'alerte. C'est le cas de ${part(premiere)} des dossiers sur la première banque, et de ${test.map(part).join(' puis ')} au test. Les autres sont le prix de la surveillance.`
    },
    apres: "J'ai fait ce calcul après le test. Il n'a donc pas de verdict.",
  },

  limites: {
    titre: 'Ce que le test ne montre pas',
    volume: ({ fois, ecart, exclus, volume }: Mesures['banque']) =>
      `La banque du test a chaque jour ${enLettres(fois)} fois les transactions de la première, à ${decimal(ecart)}${LIE}% près, et les mêmes ${enLettres(exclus)} comptes exclus. Les deux sortent du même simulateur. Un nombre de dossiers stable était donc très probable${LIE}: il n'a bougé que de ${volume.map((x) => `${signe(x)}${LIE}%`).join(' et ')}.`,
    portee: "Le test montre que mon réglage ne devait pas son résultat au hasard de la première simulation. Il ne montre pas ce qu'il donnerait avec d'autres clients, ni dans une vraie banque.",
  },

  etude: {
    titre: 'Relire juste sous le seuil',
    question: <>Pour savoir si un seuil est trop haut, on peut relire quelques dossiers juste en dessous{LIE}: les professionnels parlent de <i lang="en">below-the-line testing</i>. J'ai cherché combien il en faut.</>,
    /** La phrase de conclusion de docs/sous-le-seuil/README.md, mot pour mot. */
    conclusion: ({ relus, chances, collecte }: Mesures['etude']) =>
      `Relire ${relus} dossiers juste sous le seuil suffit pour Compte de passage, avec au moins ${chances}${LIE}% de chances de conclure juste${LIE}; pour Collecte, même ${collecte} ne suffisent pas, et pour Dispersion la règle ne sait pas reconnaître un bon seuil.`,
    limite: <>Ma règle ne marche donc que pour Compte de passage. <a href={`${DOCS}/sous-le-seuil/README.md`}>Lire l'étude</a></>,
  },

  liens: {
    titre: 'Tout relire',
    liste: {
      protocole: <><a href={`${DOCS}/protocole.md`}>Le protocole</a>, accepté avant d'ouvrir les données du test</>,
      resultats: <><a href={`${DOCS}/test/README.md`}>Les résultats bruts</a>, tels qu'ils sont sortis du calcul</>,
      lecture: <><a href={`${DOCS}/test/lecture.md`}>Ma lecture</a>, écrite après</>,
    },
  },
}
export type TextesFiabilite = typeof textes
