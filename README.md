<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/header-light.svg">
  <img alt="SATYI homelab" src="assets/header-dark.svg" width="100%">
</picture>

I design, deploy, and operate production-style infrastructure at home: a three-node Proxmox VE cluster running a K3s Kubernetes cluster alongside Docker hosts, exposed through Cloudflare Tunnels. The homelab is where I test ideas before they reach work, and where I build open-source tooling that makes running it simpler.

## Live status

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/metrics-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/metrics-light.svg">
  <img alt="Live CPU, memory, and storage usage" src="assets/metrics-dark.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/loadmap-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/loadmap-light.svg">
  <img alt="Seven-day CPU and memory heatmap" src="assets/loadmap-dark.svg" width="100%">
</picture>

## Infrastructure

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/topology-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/topology-light.svg">
  <img alt="Infrastructure map from edge to workloads" src="assets/topology-dark.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/stack-light.svg">
  <img alt="Technology stack" src="assets/stack-dark.svg" width="100%">
</picture>


<details>
<summary>Collector notices (3)</summary>

- `docker: unreachable endpoints: ssh:homelab-agent@192.168.1.74: exit status 255`
- `kubernetes: node query failed: exit status 1`
- `proxmox: Get "https://rackintosh.kismagyarorszag.com:8006/api2/json/cluster/resources": context deadline exceeded (Client.Timeout exceeded while awaiting headers)`

</details>

<sub>Snapshot 05 Dec 2026, 03:08 UTC. Rendered every four hours by <a href="https://github.com/schpeterzon/homelab-stat-for-bio">homelab-stat-for-bio</a>. Raw data: <a href="status.json">status.json</a>.</sub>
