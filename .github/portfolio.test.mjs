import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { render } from './portfolio.mjs'

const repo = name => ({ name, owner: { login: 'schpeterzon' }, private: false, visibility: 'public' })
const commit = {
  sha: 'a'.repeat(40),
  commit: { committer: { date: '2026-02-01T23:59:59Z' }, message: 'Unreviewed text' },
}

test('only approved, public projects get links and commit lookups', async () => {
  const paths = []
  const read = async path => {
    paths.push(path)
    if (path.startsWith('/users/')) return [
      repo('plectrum'), repo('unlisted'), { ...repo('atlas'), private: true },
      { ...repo('zenith'), visibility: 'private' }, { ...repo('lyra'), owner: { login: 'someone' } },
    ]
    return [commit]
  }
  const result = await render(read)
  assert.deepEqual(paths, ['/users/schpeterzon/repos?type=owner&per_page=100&page=1', '/repos/schpeterzon/plectrum/commits?per_page=1'])
  assert.match(result, /### <img [^>]+> Atlas/)
  assert.match(result, /Last commit · 1 Feb 2026/)
  assert.doesNotMatch(result, /Unreviewed|unlisted|schpeterzon\/(lyra|relay|atlas|zenith)|status\.json/)
  assert.equal(await render(read), result)
})

test('public releases move out of the preview section, including on later pages', async () => {
  const result = await render(async path => {
    if (path.endsWith('page=1') && path.startsWith('/users/')) return Array(100).fill(repo('other'))
    if (path.endsWith('page=2')) return ['lyra', 'relay', 'zenith', 'atlas'].map(repo)
    return [commit]
  })
  assert.doesNotMatch(result, /Preparing for public release/)
  assert.match(result, /\[Atlas\]\(https:\/\/github.com\/schpeterzon\/atlas\)/)
})

test('incomplete API responses cannot replace the profile', async () => {
  await assert.rejects(render(async () => []), /Empty public/)
  await assert.rejects(render(async path => path.startsWith('/users/') ? [repo('plectrum')] : []), /Invalid commit/)
  await assert.rejects(render(async () => { throw new Error('rate limit') }), /rate limit/)
})

test('both banners have light and dark assets with accessible fallbacks', async () => {
  const result = await render(async path => path.startsWith('/users/') ? [repo('plectrum')] : [commit])
  const banners = [...result.matchAll(/<picture>([\s\S]*?)<\/picture>/g)]
  assert.equal(banners.length, 2)
  for (const [index, name] of ['wordmark', 'infrastructure'].entries()) {
    const markup = banners[index][1]
    assert.ok(markup.includes(`media="(prefers-color-scheme: dark)" srcset="assets/${name}-dark.svg"`))
    assert.ok(markup.includes(`<img src="assets/${name}-light.svg"`))
    assert.match(markup, /alt="[^"]+"/)
    for (const theme of ['light', 'dark']) {
      const file = new URL(`../assets/${name}-${theme}.svg`, import.meta.url)
      assert.match(await readFile(file, 'utf8'), /<svg [^>]+>/)
    }
  }
})

test('satyi keeps the GitHub account links and shows both project sections', async () => {
  const result = await render(async path => path.startsWith('/users/') ? [repo('plectrum')] : [commit])
  assert.match(result, /alt="satyi · Infrastructure/)
  assert.match(result, /## Preparing for public release[\s\S]*## Public projects/)
  assert.match(result, /Relay · Cross-device sharing\n\n\*\*Concept\.\*\*/)
  assert.match(result, /\[Plectrum\]\(https:\/\/github.com\/schpeterzon\/plectrum\)/)
  for (const name of ['lyra', 'relay', 'zenith', 'atlas']) {
    assert.ok(result.includes(`src="assets/${name}.svg"`))
    const svg = await readFile(new URL(`../assets/${name}.svg`, import.meta.url), 'utf8')
    assert.match(svg, /<svg [^>]+>/)
  }
})
