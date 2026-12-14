<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/wordmark-dark.svg">
  <img src="assets/wordmark-light.svg" alt="satyi · Infrastructure, automation and software" width="100%">
</picture>

I run my own servers and build tools for the work that comes with them, from deploying a change to finding the right recovery guide during an outage.

## Infrastructure & automation

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/infrastructure-dark.svg">
  <img src="assets/infrastructure-light.svg" alt="3 Proxmox servers, 25+ Compose projects and 45+ Docker containers" width="100%">
</picture>

- **Deployments.** A systemd timer checks GitHub every five minutes and deploys changes to a containerized service.
- **Backup and recovery.** I automated daily encrypted file backups. In a recovery drill, I booted a restored VM and verified all ten sample files against their original checksums.

## Preparing for public release

### <img src="assets/lyra.svg" width="23" height="23" align="middle" alt=""> Lyra · AI agent workspace

Lyra takes a coding task from a short brief to a pull request. Agents can now plan the work, run checks and pause for approval.

### <img src="assets/relay.svg" width="23" height="23" align="middle" alt=""> Relay · Cross-device sharing

**Concept.** Relay would let trusted devices share a clipboard, transfer files and pick up open tabs. You could send a screenshot straight to Lyra or save a link to Atlas.

### <img src="assets/zenith.svg" width="23" height="23" align="middle" alt=""> Zenith · Self-hosted dashboard

One board for services, home devices and AI tasks. The latest build adds command search and a queue where you can approve or reject agent actions.

### <img src="assets/atlas.svg" width="23" height="23" align="middle" alt=""> Atlas · Offline documentation

Atlas turns Markdown guides into one HTML file you can open during an outage. Search, bookmarks and the original text all work offline.

## Public projects

**[Plectrum](https://github.com/schpeterzon/plectrum)** &nbsp; <sub>[Last commit · 12 Dec 2026](https://github.com/schpeterzon/plectrum/commit/c4c3b097ddceb49e23fd025c1f8f4f5fb5acd012)</sub>

A KDE Plasma desktop with a circular app launcher, an audio visualizer and support for osu! skins.

**[Homelab Stat for Bio](https://github.com/schpeterzon/homelab-stat-for-bio)** &nbsp; <sub>[Last commit · 2 Oct 2026](https://github.com/schpeterzon/homelab-stat-for-bio/commit/3c9624b48b2fdd0af23bb6584ccc0b697604bdb8)</sub>

A Go tool that turns infrastructure metrics into SVG cards for GitHub READMEs, with layouts for light and dark themes.

**[Study Timer](https://github.com/schpeterzon/study-timer)** &nbsp; <sub>[Last commit · 5 Nov 2026](https://github.com/schpeterzon/study-timer/commit/16d538ec736a322daa59e4b416a6261594c60ccc)</sub>

A browser timer that alternates focus sessions and breaks. Choose your intervals, switch to fullscreen and track daily totals without an account.

## Tools I use

**Infrastructure** &nbsp; `Proxmox VE` `NixOS` `Docker` `Docker Compose` `Portainer`<br>
**Networking** &nbsp; `Tailscale` `Cloudflare Tunnel` `NGINX` `Pi-hole`<br>
**Monitoring & backups** &nbsp; `Prometheus` `Grafana` `Proxmox Backup Server` `ZFS`<br>
**Automation** &nbsp; `Ansible` `Bash` `systemd timers` `GitHub Actions`<br>
**Home automation** &nbsp; `Home Assistant` `MQTT`<br>
**Software** &nbsp; `TypeScript` `JavaScript` `Node.js` `Python` `Go` `SQLite`<br>
**Build & test** &nbsp; `Git` `Vite` `Vitest` `esbuild`<br>
**Linux desktop** &nbsp; `KDE Plasma` `QML` `Wayland` `GTK 4`<br>
**Local AI** &nbsp; `Ollama` `Open WebUI` `ComfyUI`

I use Node.js and CalDAV to keep my calendar in sync with scheduled jobs. GitHub Actions checks this portfolio daily, updates commit links and moves projects into the public section when their repositories go public.
