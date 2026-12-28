import { Cadre, PROJET } from './Cadre.tsx'
import { type Index, useJson } from './donnees.ts'
import { TIRAGES } from './moteur/resultat.ts'
import { entier } from './textes.ts'

export default function Methode() {
  const { lu } = useJson<Index>('/courses/index.json')
  const saisons = [...new Set(lu?.courses.map((c) => c.saison))]
  return (
    <Cadre page="/methode" titre="Méthode">
      <article className="texte">
        <h1 className="titre-page">Comment une course est rejouée</h1>
        <section>
          <h2>Le principe</h2>
          <p>
            Le site n'invente pas une course. Il part des vrais temps d'un pilote, tour par tour, et ne change que ce que sa stratégie change. Avec
            son vrai plan, il redonne donc exactement la vraie course.
          </p>
          <p>Quand vous déplacez un arrêt, chaque tour est recalculé avec :</p>
          <ul>
            <li><strong>L'usure des pneus.</strong> Le temps perdu à chaque tour de vie d'un pneu, mesuré sur les tours sans trafic ni incident de cette course.</li>
            <li><strong>L'arrêt.</strong> Le temps que les pilotes ont vraiment perdu aux stands ce jour-là.</li>
            <li><strong>Le trafic.</strong> Une voiture qui en suit une autre de près roule moins vite.</li>
            <li><strong>Les dépassements.</strong> Passer dépend de l'écart, de la différence de rythme et de la durée du duel, d'après les vrais dépassements des autres courses.</li>
            <li><strong>Les neutralisations.</strong> Derrière une voiture de sécurité, les écarts disparaissent et seule la place dans la file compte.</li>
          </ul>
          <p>
            Rien de tout cela n'est connu exactement. Le calcul est donc refait {entier(TIRAGES)} fois, en tirant chaque valeur au hasard autour de sa
            mesure. « Dans 30 % des simulations » veut dire : dans 30 de ces calculs sur 100.
          </p>
        </section>
        <section>
          <h2>Les données</h2>
          <p>
            Les temps au tour, les pneus, les arrêts et les messages de la direction de course viennent
            d'<a href="https://openf1.org">OpenF1</a>.
            {lu && ` Le site couvre ${lu.courses.length} courses de ${saisons.join(' et ')}, dont ${lu.courses.filter((c) => c.modifiables).length} où au moins un pilote est modifiable.`}
          </p>
          <p>Un pilote n'est pas modifiable s'il a abandonné, si ses pneus sont inconnus ou si son arrêt a été une réparation. La liste des pilotes dit pourquoi.</p>
        </section>
        <section>
          <h2>Les limites</h2>
          <ul>
            <li><strong>Les autres pilotes ne réagissent pas.</strong> Ils gardent leur vraie course, même quand un arrêt avancé les menace.</li>
            <li><strong>Un pneu ne s'effondre pas.</strong> L'usure est régulière dans le calcul. Un relais bien plus long que ceux vus ce jour-là est donc refusé.</li>
            <li><strong>Un seul pilote change à la fois.</strong> Pas de stratégie commune entre coéquipiers.</li>
            <li><strong>La place à l'arrivée n'a pas été testée.</strong> Le moteur l'a été quelques tours après l'arrêt. La <a href="/fiabilite">page Fiabilité</a> donne les résultats, bons et mauvais.</li>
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
      </article>
    </Cadre>
  )
}
