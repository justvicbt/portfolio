/** L'écriture des nombres dans une langue, avec un vrai signe moins. */
export function nombres(langue: string) {
  const formater = (options: Intl.NumberFormatOptions) => {
    const f = new Intl.NumberFormat(langue, options)
    return (n: number) => f.format(n).replace('-', '−')
  }
  const une = { minimumFractionDigits: 1, maximumFractionDigits: 1 }
  return { entier: formater({ maximumFractionDigits: 0 }), decimal: formater(une), signe: formater({ ...une, signDisplay: 'exceptZero' }) }
}

export const majuscule = (texte: string) => texte[0].toUpperCase() + texte.slice(1)
