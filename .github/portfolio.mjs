import { readFile, writeFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'

// Every text on the page is in portfolio.json, and only the projects listed there may appear on the profile.
// The pictures show the same texts, so run portfolio-draw.py after changing one.
// Use the public repository name for each slug. "soon" shows a project before its repository is public.
const { headline, about, projects, tools } =
  JSON.parse(await readFile(new URL('portfolio.json', import.meta.url), 'utf8'))

const owner = 'schpeterzon'
const list = new Intl.ListFormat('en-GB')

// Public endpoint only. No account token, private repository queries or external feeds.
async function github(path) {
  const response = await fetch('https://api.github.com' + path, {
    headers: { Accept: 'application/vnd.github+json' },
    signal: AbortSignal.timeout(15000), redirect: 'error',
  })
  if (!response.ok) throw new Error(`GitHub returned ${response.status} for ${path}`)
  return response.json()
}

// Four files per picture: for a computer and for a phone, each for a dark and a light page.
// The README is also phone-sized next to the sidebar of a window 768 to 900 pixels wide.
// GitHub replaces every rule that contains "(prefers-color-scheme: dark)" when a visitor has picked a theme by hand.
// That would drop the width from the phone rule, so there it is written without the space, which GitHub leaves alone.
const narrow = ['(max-width: 600px)', '(min-width: 768px) and (max-width: 900px)']

const signs = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }
const escape = text => text.replace(/[&<>"]/g, sign => signs[sign])

function picture(name, alt) {
  const file = `assets/page/${name}`
  return [
    '<picture>',
    `<source media="${narrow.map(width => `${width} and (prefers-color-scheme:dark)`).join(', ')}" srcset="${file}-phone-dark.svg">`,
    `<source media="${narrow.join(', ')}" srcset="${file}-phone-light.svg">`,
    `<source media="(prefers-color-scheme: dark)" srcset="${file}-dark.svg">`,
    `<img src="${file}-light.svg" alt="${escape(alt)}" width="100%" align="top">`,
    '</picture>',
  ].join('')
}

export async function render(read = github) {
  const published = new Set()
  for (let page = 1; ; page++) {
    const repos = await read(`/users/${owner}/repos?type=owner&per_page=100&page=${page}`)
    for (const repo of repos) {
      if (repo.owner.login === owner && repo.private === false && repo.visibility === 'public') {
        published.add(repo.name.toLowerCase())
      }
    }
    if (repos.length < 100) break
  }

  const available = []
  const upcoming = []
  for (const { slug, name, summary, soon } of projects) {
    if (published.has(slug)) {
      available.push(`<a href="https://github.com/${owner}/${slug}">${picture(slug, `${name}. ${summary}`)}</a>`)
    } else if (soon) {
      upcoming.push(picture(`${slug}-soon`, `${name}. ${summary} Not public yet.`))
    }
  }
  if (!available.length) throw new Error('Empty public project list, keeping the previous README')

  // One line per picture and no blank lines, so that the pictures touch each other.
  return [
    '<!-- This file is rewritten every day. To change it, see .github/portfolio.mjs. -->',
    picture('top', `satyi. ${headline.join(' ')} ${about}`),
    ...available,
    ...upcoming,
    picture('tools', Object.entries(tools).map(([title, items]) => `${title} ${list.format(items)}.`).join(' ')),
  ].join('\n') + '\n'
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await writeFile(new URL('../README.md', import.meta.url), await render())
}
