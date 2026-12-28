import { Cadre, DEPOT, LICENCE, PROJET } from './Cadre.tsx'
import { type Index, useJson } from './donnees.ts'
import { TIRAGES } from './moteur/resultat.ts'
import { entier, pluriel } from './textes.ts'

export default function Methode() {
  const { lu } = useJson<Index>('/donnees/index.json')
  const saisons = [...new Set(lu?.courses.map((c) => c.saison))]
  return (
    <Cadre page="/methode" titre="Méthode">
      <article className="texte">
        <h1 className="titre-page">Comment une course est rejouée</h1>
        <section>
          <h2>Le principe</h2>
          <p>
            Le site part des vrais temps d'un pilote, tour par tour, et ne change que ce qui dépend de sa stratégie. Si vous gardez son vrai plan,
            vous retrouvez donc exactement la vraie course.
          </p>
          <p>Quand vous déplacez un arrêt, le site recalcule chaque tour avec :</p>
          <ul>
            <li>l'usure des pneus, c'est-à-dire le temps perdu à chaque tour de vie d'un pneu, mesuré sur les tours sans trafic ni incident de cette course ;</li>
            <li>le temps que les pilotes ont vraiment perdu aux stands ce jour-là ;</li>
            <li>le trafic, parce qu'une voiture qui en suit une autre de près roule moins vite ;</li>
            <li>les dépassements, plus ou moins faciles selon l'écart, la différence de rythme et la durée du duel, d'après les vrais dépassements des autres courses ;</li>
            <li>les voitures de sécurité, derrière lesquelles les écarts disparaissent et seule la place dans la file compte.</li>
          </ul>
          <p>
            Aucune de ces valeurs n'est connue exactement. Le site refait donc le calcul {entier(TIRAGES)} fois, en tirant à chaque fois les valeurs au
            hasard autour de ce qui a été mesuré. « Dans 30 % des simulations » veut dire que c'est arrivé dans {entier(TIRAGES * 0.3)} de ces {entier(TIRAGES)} calculs.
          </p>
        </section>
        <section>
          <h2>Les données</h2>
          <p>
            Les temps au tour, les pneus, les arrêts et les messages de la direction de course viennent
            d'<a href="https://openf1.org">OpenF1</a>.
            {lu && ` Le site contient ${pluriel(lu.courses.length, 'course')} de ${saisons.join(' et ')}, et vous pouvez modifier au moins un pilote dans ${lu.courses.filter((c) => c.modifiables).length} d'entre elles.`}
          </p>
          <p>
            Certains pilotes ne sont pas modifiables, par exemple parce qu'ils ont abandonné, que leurs pneus sont inconnus ou que leur arrêt a été une
            réparation. La raison est écrite sous leur nom, dans la liste des pilotes.
          </p>
        </section>
        <section>
          <h2>Les limites</h2>
          <ul>
            <li><strong>Les autres pilotes ne réagissent pas.</strong> Ils gardent leur vraie course, même quand un arrêt avancé les menace.</li>
            <li><strong>Dans le calcul, un pneu ne s'effondre jamais.</strong> Il s'use de façon régulière, et le site refuse donc un relais bien plus long que ceux vus ce jour-là.</li>
            <li><strong>On ne modifie qu'un pilote à la fois.</strong> Vous ne pouvez donc pas essayer une stratégie commune à deux coéquipiers.</li>
            <li>
              <strong>La maquette n'a pas de relief.</strong> Le tracé vient des vraies positions, mais il est dessiné à plat. À Suzuka, le pont est surélevé
              seulement pour montrer quel passage est au-dessus.
            </li>
            <li>
              <strong>Entre deux passages sur la ligne, la place des voitures est estimée.</strong> Je connais l'heure de chaque passage et,
              dans le tour, je suppose que chaque voiture ralentit et accélère aux mêmes endroits que lors d'un tour rapide.
            </li>
            <li>
              <strong>La place à l'arrivée n'a pas été testée.</strong> Le test se termine quelques tours après l'arrêt aux stands. Les résultats, bons et
              mauvais, sont sur la <a href="/fiabilite">page Fiabilité</a>.
            </li>
          </ul>
        </section>
        <section>
          <h2>Pour aller plus loin</h2>
          <ul>
            <li><a href={`${PROJET}/docs/rejeu/README.md`}>L'étude complète</a>, avec les choix et les erreurs</li>
            <li><a href={`${PROJET}/src/paddock/rejeu`}>Le moteur de référence</a>, en Python</li>
            <li><a href={`${PROJET}/site`}>Le code de ce site</a>, en TypeScript, vérifié contre le moteur Python</li>
          </ul>
        </section>
        <section id="mentions">
          <h2>Mentions</h2>
          <ul>
            <li><strong>Éditeur.</strong> Victor Bessaguet, à titre personnel et sans but commercial.</li>
            <li><strong>Contact.</strong> Par <a href={`${DEPOT}/issues`}>GitHub</a>.</li>
            <li><strong>Hébergeur.</strong> Vercel Inc., 440 N Barranca Avenue #4133, Covina, CA 91723, États-Unis, <a href="https://vercel.com">vercel.com</a>.</li>
            <li>
              <strong>Données.</strong> <a href="https://openf1.org">OpenF1</a>, sous licence <a href={LICENCE}>CC BY-NC-SA 4.0</a>. Elles ont été nettoyées
              et réduites à ce que le rejeu utilise. Les fichiers de courses de ce site restent sous la même licence.
            </li>
            <li><strong>Retrait.</strong> Un ayant droit peut demander le retrait de données par <a href={`${DEPOT}/issues`}>GitHub</a>.</li>
            <li><strong>Vie privée.</strong> Pas de cookie ni de mesure d'audience. Seul le choix du thème est gardé, dans votre navigateur.</li>
          </ul>
        </section>
      </article>
    </Cadre>
  )
}
