import type { ReactNode } from 'react'

/** Un titre à gauche, son texte à droite. */
export function Partie({ titre, id, children }: { titre: string; id?: string; children: ReactNode }) {
  return <section className="partie" id={id}><h2>{titre}</h2><div>{children}</div></section>
}

export const Liste = ({ de }: { de: Record<string, ReactNode> }) => <ul>{Object.entries(de).map(([cle, texte]) => <li key={cle}>{texte}</li>)}</ul>
