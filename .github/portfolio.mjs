import { writeFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'

// Only these projects and these editorial notes may appear on the profile.
// Use the intended public repository name for each slug.
const projects = [
  {
    name: 'Lyra', slug: 'lyra', focus: 'AI agent workspace',
    summary: 'Lyra takes a coding task from a short brief to a pull request. Agents can now plan the work, run checks and pause for approval.',
  },
  {
    name: 'Relay', slug: 'relay', focus: 'Cross-device sharing',
    summary: 'Relay would let trusted devices share a clipboard, transfer files and pick up open tabs. You could send a screenshot straight to Lyra or save a link to Atlas.',
    stage: 'Concept',
  },
  {
    name: 'Zenith', slug: 'zenith', focus: 'Self-hosted dashboard',
    summary: 'One board for services, home devices and AI tasks. The latest build adds command search and a queue where you can approve or reject agent actions.',
  },
  {
    name: 'Atlas', slug: 'atlas', focus: 'Offline documentation',
    summary: 'Atlas turns Markdown guides into one HTML file you can open during an outage. Search, bookmarks and the original text all work offline.',
  },
  {
    name: 'Plectrum', slug: 'plectrum',
    summary: 'A KDE Plasma desktop with a circular app launcher, an audio visualizer and support for osu! skins.',
  },
  {
    name: 'Homelab Stat for Bio', slug: 'homelab-stat-for-bio',
    summary: 'A Go tool that turns infrastructure metrics into SVG cards for GitHub READMEs, with layouts for light and dark themes.',
  },
  {
    name: 'Study Timer', slug: 'study-timer',
    summary: 'A browser timer that alternates focus sessions and breaks. Choose your intervals, switch to fullscreen and track daily totals without an account.',
  },
]

const tools = [
  ['Infrastructure', 'Proxmox VE', 'NixOS', 'Docker', 'Docker Compose', 'Portainer'],
  ['Networking', 'Tailscale', 'Cloudflare Tunnel', 'NGINX', 'Pi-hole'],
  ['Monitoring & backups', 'Prometheus', 'Grafana', 'Proxmox Backup Server', 'ZFS'],
  ['Automation', 'Ansible', 'Bash', 'systemd timers', 'GitHub Actions'],
  ['Home automation', 'Home Assistant', 'MQTT'],
  ['Software', 'TypeScript', 'JavaScript', 'Node.js', 'Python', 'Go', 'SQLite'],
  ['Build & test', 'Git', 'Vite', 'Vitest', 'esbuild'],
  ['Linux desktop', 'KDE Plasma', 'QML', 'Wayland', 'GTK 4'],
  ['Local AI', 'Ollama', 'Open WebUI', 'ComfyUI'],
]

const owner = 'schpeterzon'
const dateFormat = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC',
})

// Public endpoints only. No account token, private repository queries or external feeds.
async function github(path) {
  const response = await fetch('https://api.github.com' + path, {
    headers: { Accept: 'application/vnd.github+json' },
    signal: AbortSignal.timeout(15000), redirect: 'error',
  })
  if (!response.ok) throw new Error(`GitHub returned ${response.status} for ${path}`)
  return response.json()
}

function banner(name, alt) {
  return `<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/${name}-dark.svg">
  <img src="assets/${name}-light.svg" alt="${alt}" width="100%">
</picture>`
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

  const upcoming = []
  const available = []
  for (const { name, slug, focus, summary, stage } of projects) {
    const icon = focus ? `<img src="assets/${slug}.svg" width="23" height="23" align="middle" alt=""> ` : ''
    if (!published.has(slug)) {
      if (focus) {
        const note = stage ? `**${stage}.** ${summary}` : summary
        upcoming.push(`### ${icon}${name} · ${focus}\n\n${note}`)
      }
      continue
    }
    const [latest] = await read(`/repos/${owner}/${slug}/commits?per_page=1`)
    const date = latest?.commit?.committer?.date
    if (!date || !/^[0-9a-f]{40}$/.test(latest.sha)) throw new Error(`Invalid commit for ${slug}`)
    const url = `https://github.com/${owner}/${slug}`
    const updated = dateFormat.format(new Date(date))
    available.push(`${icon}**[${name}](${url})** &nbsp; <sub>[Last commit · ${updated}](${url}/commit/${latest.sha})</sub>\n\n${summary}`)
  }
  if (!available.length) throw new Error('Empty public project list, keeping the previous README')
  return [
    banner('wordmark', 'satyi · Infrastructure, automation and software'),
    'I run my own servers and build tools for the work that comes with them, from deploying a change to finding the right recovery guide during an outage.',
    '## Infrastructure & automation',
    banner('infrastructure', '3 Proxmox servers, 25+ Compose projects and 45+ Docker containers'),
    '- **Deployments.** A systemd timer checks GitHub every five minutes and deploys changes to a containerized service.\n- **Backup and recovery.** I automated daily encrypted file backups. In a recovery drill, I booted a restored VM and verified all ten sample files against their original checksums.',
    ...(upcoming.length ? ['## Preparing for public release', ...upcoming] : []),
    '## Public projects', ...available,
    '## Tools I use',
    tools.map(([category, ...items]) =>
      `**${category}** &nbsp; ${items.map(item => '`' + item + '`').join(' ')}`
    ).join('<br>\n'),
    'I use Node.js and CalDAV to keep my calendar in sync with scheduled jobs. GitHub Actions checks this portfolio daily, updates commit links and moves projects into the public section when their repositories go public.',
  ].join('\n\n') + '\n'
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await writeFile(new URL('../README.md', import.meta.url), await render())
}
