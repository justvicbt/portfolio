import { execFileSync } from 'node:child_process'
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { afterAll, describe, expect, it, test } from 'vitest'
import { PAGES, langueDe, pageDe } from '../src/adresse.ts'
import vercel from '../vercel.json' with { type: 'json' }

const site = (chemin: string) => new URL(`../${chemin}`, import.meta.url)

describe('adresses servies par Vercel', () => {
  // La syntaxe de Vercel est celle de path-to-regexp : un nom, avec un motif entre parenthèses s'il est restreint.
  const motifs = vercel.rewrites.map(({ source }) =>
    new RegExp(`^${source.replace(/:\w+(\([^)]*\))?/g, (_, motif: string | undefined) => motif ?? '([^/]+)')}$`))
  const servie = (url: string) => motifs.some((m) => m.test(url))
  const destination = (url: string) => vercel.rewrites[motifs.findIndex((m) => m.test(url))]?.destination
  it('chaque page a son adresse, un fichier absent reste absent', () => {
    for (const url of ['/2025/suzuka', '/2026/yas-marina-circuit', '/courses', '/fiabilite', '/methode']) expect(servie(url), url).toBe(true)
    for (const url of ['/donnees/2031-nulle-part.json', '/assets/x.js', '/2025', '/fiabilite.json', '/partage.png']) expect(servie(url), url).toBe(false)
  })
  it('le site et Vercel reconnaissent les mêmes courses ; le reste est la page 404', () => {
    for (const url of ['/2025/suzuka', '/2027/algarve-international-circuit', '/en/2025/suzuka']) expect([servie(url), pageDe(url)], url).toEqual([true, 'rejouer'])
    for (const url of ['/nimporte', '/2025', '/2025/suzuka/tour', '/Courses', '/en/nimporte', '/en/courses', '/en/2025', '/en/en/2025/suzuka']) {
      expect([servie(url), pageDe(url)], url).toEqual([false, null])
    }
  })
  it('chaque page est servie dans sa langue', () => {
    const adresses = [...Object.values(PAGES).flatMap(({ fr, en }) => [fr, en]), '/2025/suzuka', '/en/2025/suzuka'].filter((url) => url !== '/')
    for (const url of adresses) expect(destination(url), url).toBe(langueDe(url) === 'en' ? '/en.html' : '/index.html')
  })
  it("une barre à la fin renvoie à l'adresse sans barre", () => expect(vercel.trailingSlash).toBe(false))
  it('seuls les fichiers dont le nom change à chaque version restent un an en cache', () => {
    const [{ source, headers }] = vercel.headers
    expect(vercel.headers.length).toBe(1)
    expect(headers).toEqual([{ key: 'Cache-Control', value: 'public, max-age=31536000, immutable' }])
    for (const url of ['/assets/index-ByYCEduo.js', '/assets/police.woff2']) expect(url).toMatch(new RegExp(`^${source}$`))
    for (const url of ['/', '/donnees/index.json', '/fiabilite.json', '/partage.png']) expect(url).not.toMatch(new RegExp(`^${source}$`))
  })
  it("aucune page ne porte le nom d'un fichier ou d'un dossier public, que Vercel servirait à sa place", () => {
    for (const page of ['courses', 'fiabilite', 'methode', '2025', '2026', 'en']) expect(existsSync(site(`public/${page}`)), page).toBe(false)
  })
})

describe('construction ignorée seulement si site/ est inchangé', () => {
  const depot = mkdtempSync(join(tmpdir(), 'paddock-'))
  afterAll(() => rmSync(depot, { recursive: true }))
  const git = (...args: string[]) => execFileSync('git', ['-C', depot, '-c', 'user.name=x', '-c', 'user.email=x@x', ...args], { encoding: 'utf8' }).trim()
  const commit = (fichier: string) => {
    writeFileSync(join(depot, fichier), String(Math.random()))
    git('add', '.')
    git('commit', '-qm', fichier)
    return git('rev-parse', 'HEAD')
  }
  /** 0 : Vercel ignore la construction. 1 : il construit. */
  const code = (precedent?: string) => {
    try {
      execFileSync('sh', ['-c', vercel.ignoreCommand], { cwd: join(depot, 'site'), stdio: 'ignore', env: { PATH: process.env.PATH, ...(precedent === undefined ? {} : { VERCEL_GIT_PREVIOUS_SHA: precedent }) } })
      return 0
    } catch (e) {
      return (e as { status: number }).status
    }
  }
  it('compare avec le dernier déploiement, et construit en cas de doute', () => {
    git('init', '-q')
    execFileSync('mkdir', [join(depot, 'site')])
    const premier = commit('site/a')
    commit('ailleurs')
    expect(code(premier)).toBe(0)
    expect(code('')).toBe(1)                                          // premier déploiement
    expect(code()).toBe(1)                                            // variables de Vercel non exposées
    expect(code('0123456789012345678901234567890123456789')).toBe(1)  // plus ancien que les dix commits clonés
    commit('site/b')
    commit('ailleurs')
    expect(code(premier)).toBe(1)                                     // site/ a changé avant le dernier commit
  })
})

test.each([['index.html', 'fr', '/partage.png', '/'], ['en.html', 'en', '/partage-en.png', '/en']])("%s annonce sa langue, son adresse et son image de partage, à la bonne taille", (fichier, langue, image, adresse) => {
  const html = readFileSync(site(fichier), 'utf8')
  expect(html).toContain(`<html lang="${langue}">`)
  const lire = (nom: string) => new RegExp(`property="${nom}" content="([^"]+)"`).exec(html)![1]
  const png = readFileSync(site(`public${new URL(lire('og:image')).pathname}`))
  expect([png.readUInt32BE(16), png.readUInt32BE(20)]).toEqual([Number(lire('og:image:width')), Number(lire('og:image:height'))])
  expect([new URL(lire('og:image')).pathname, new URL(lire('og:url')).pathname]).toEqual([image, adresse])
  expect(new URL(lire('og:image')).origin).toBe(new URL(lire('og:url')).origin)
  // Les deux fichiers annoncent les mêmes choses.
  const annonces = (f: string) => [...readFileSync(site(f), 'utf8').matchAll(/(?:name|property)="([^"]+)"/g)].map((m) => m[1])
  expect(annonces('en.html')).toEqual(annonces('index.html'))
})
