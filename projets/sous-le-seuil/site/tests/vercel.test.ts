import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { afterAll, describe, expect, it } from 'vitest'
import { LANGUES, PAGES, pageDe } from '../src/adresse.ts'
import vercel from '../vercel.json' with { type: 'json' }

describe('adresses servies par Vercel', () => {
  it('chaque page, sauf l’accueil, est servie dans sa langue, et rien d’autre ne l’est', () => {
    const attendues = LANGUES.flatMap((l) => Object.values(PAGES).map((p) => ({ source: p[l], destination: l === 'en' ? '/en.html' : '/index.html' })))
    expect(vercel.rewrites).toEqual(attendues.filter(({ source }) => source !== '/'))
  })
  it("une adresse inconnue n'est réécrite nulle part : Vercel répond 404 avec 404.html, et le site affiche sa page 404", () => {
    for (const url of ['/nimporte', '/en/nimporte', '/en/fiabilite', '/Methode', '/donnees/x.json']) {
      expect([vercel.rewrites.some(({ source }) => source === url), pageDe(url)], url).toEqual([false, null])
    }
    expect(vercel.rewrites.map(({ source }) => source).join()).not.toMatch(/[:(*]/)        // aucun motif, donc la comparaison suffit
  })
  it("une barre à la fin renvoie à l'adresse sans barre", () => expect(vercel.trailingSlash).toBe(false))
  it('seule main est déployée', () => expect(vercel.git.deploymentEnabled).toEqual({ '**': false, main: true }))
  it('seuls les fichiers dont le nom change à chaque version restent un an en cache', () => {
    const [{ source, headers }] = vercel.headers
    expect(vercel.headers.length).toBe(1)
    expect(headers).toEqual([{ key: 'Cache-Control', value: 'public, max-age=31536000, immutable' }])
    for (const url of ['/assets/main-CKDdJadP.js', '/assets/police.woff2']) expect(url).toMatch(new RegExp(`^${source}$`))
    for (const url of ['/', '/donnees/reglages.json', '/partage.png']) expect(url).not.toMatch(new RegExp(`^${source}$`))
  })
  it("aucune page ne porte le nom d'un fichier ou d'un dossier public, que Vercel servirait à sa place", () => {
    for (const page of ['fiabilite', 'methode', 'en']) expect(existsSync(new URL(`../public/${page}`, import.meta.url)), page).toBe(false)
  })
})

describe('construction ignorée seulement si site/ est inchangé', () => {
  const depot = mkdtempSync(join(tmpdir(), 'seuil-'))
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
    mkdirSync(join(depot, 'site'))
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
