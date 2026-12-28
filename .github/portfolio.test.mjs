import { readdir, readFile } from 'node:fs/promises'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { render } from './portfolio.mjs'

const repo = name => ({ name, owner: { login: 'schpeterzon' }, private: false, visibility: 'public' })
const now = ['rice-studio', 'punchcard', 'plectrum']
const later = ['lyra', 'zenith', 'atlas']
const links = page => [...page.matchAll(/<a href="([^"]+)"><picture>.*?srcset="assets\/page\/([a-z-]+)-phone-dark\.svg"/g)]
  .map(([, url, picture]) => `${url} ${picture}`)
const link = slug => `https://github.com/schpeterzon/${slug} ${slug}`

test('only listed, public projects get a link, with a single request', async () => {
  const paths = []
  const read = async path => {
    paths.push(path)
    return [
      repo('plectrum'), repo('unlisted'), { ...repo('atlas'), private: true },
      { ...repo('zenith'), visibility: 'private' }, { ...repo('lyra'), owner: { login: 'someone' } },
    ]
  }
  const page = await render(read)
  assert.deepEqual(paths, ['/users/schpeterzon/repos?type=owner&per_page=100&page=1'])
  assert.deepEqual(links(page), [link('plectrum')])
  assert.doesNotMatch(page, /unlisted|rice-studio|punchcard/)
  for (const slug of later) assert.match(page, new RegExp(`assets/page/${slug}-soon-light\\.svg" alt="[^"]+ Not public yet\\."`))
  assert.equal(await render(read), page)
})

test('a release turns "soon" into a link below the other links, also when it is on a later page', async () => {
  const before = await render(async () => now.map(repo))
  assert.deepEqual(links(before), now.map(link))
  assert.equal(before.match(/Not public yet/g).length, 3)
  const after = await render(async path => path.endsWith('&page=1') ? Array(100).fill(repo('other')) : [...now, 'atlas'].map(repo))
  assert.deepEqual(links(after), [...now, 'atlas'].map(link))
  assert.doesNotMatch(after, /atlas-soon/)
  assert.equal(after.match(/Not public yet/g).length, 2)
})

test('an empty or broken answer from GitHub cannot replace the profile', async () => {
  await assert.rejects(render(async () => []), /Empty public/)
  await assert.rejects(render(async () => [repo('other')]), /Empty public/)
  await assert.rejects(render(async () => ({ message: 'unexpected' })), TypeError)
  await assert.rejects(render(async () => { throw new Error('rate limit') }), /rate limit/)
})

test('every picture exists in four versions, is drawn, is labelled with its alt text and loads nothing', async () => {
  const used = new Set()
  for (const names of [now, [...now, ...later]]) {
    const page = await render(async () => names.map(repo))
    const [note, ...rows] = page.trimEnd().split('\n')
    assert.match(note, /^<!-- .* -->$/)
    assert.equal(rows.length, 8)
    for (const row of rows) {
      const [, picture] = row.match(/^(?:<a href="[^"]+">)?<picture>(.+)<\/picture>(?:<\/a>)?$/)
      const alt = picture.match(/ alt="([^"]+)"/)[1]
      const files = [...picture.matchAll(/(?:srcset|src)="assets\/page\/([^"]+)"/g)].map(match => match[1])
      assert.deepEqual(files.map(file => file.match(/(-phone)?-(dark|light)\.svg$/)[0]),
        ['-phone-dark.svg', '-phone-light.svg', '-dark.svg', '-light.svg'])
      for (const file of files) {
        used.add(file)
        const svg = await readFile(new URL(`../assets/page/${file}`, import.meta.url), 'utf8')
        assert.equal(svg.match(/^<svg [^>]*aria-label="([^"]+)"/)[1], alt, `${file} is out of date, run portfolio-draw.py`)
        assert.match(svg, /<path [^>]*d="M[^"]{50,}"/, `${file} is empty`)
        assert.doesNotMatch(svg, /&(?!amp;|lt;|gt;|quot;)/, `${file} has a loose & and won't load`)
        assert.doesNotMatch(svg.replace('xmlns="http://www.w3.org/2000/svg"', ''), /https?:|<script|<image|<use|url\(|@import|href/)
      }
    }
  }
  assert.deepEqual([...used].sort(), (await readdir(new URL('../assets/page/', import.meta.url))).sort())
})
