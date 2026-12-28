---
name: bugbounty-supply-chain
description: >
  Supply chain checks on authorized targets. Use for npx confusion, unclaimed package names, and CI or build agent exposure.
---

# Bug bounty: supply chain

## Scope rule

Test only targets the user is authorized to test. Read the program's rules first. If scope is unclear, ask
before sending traffic. Use the user's own test accounts, read the least data that proves impact, and do not
run denial-of-service or destructive tests.

## Supply chain

### npx confusion
- **When:** scripts, docs or CI run `npx NAME`, or a scoped package `@org/tool` exposes an unscoped `bin` name.
- **Test:** collect names from `package.json`, bundles and README files, including `bunx`, `yarn dlx` and `pnpm dlx`. Check whether each exists: `https://registry.npmjs.org/NAME` returning 404 means unclaimed.
- **Why:** if no local, PATH or cached binary matches, `npx` fetches a public package with that name.
- **Impact:** code execution on developer or CI machines. Show that someone really runs the command: Brave closed one such report as informative because its own infrastructure was not affected. (CTBB: npxconfuse)
- **Fix to suggest:** `npx @org/tool`, `npx --no NAME`, or reserving the name. (CTBB: npxconfuse)
- Note: publishing a package reaches real users. Get written permission first; the 404 plus the vulnerable command is often enough.

## Build systems

### Build agents
Log-masking rules can hold the secrets they hide, as in Azure DevOps job messages, and agent key files may be readable by local users. (CTBB: Azure agent) Do not take over live agent sessions. `(general knowledge)`

## Research sources

- Azure agent: "Azure DevOps Agent Interception", Diyan Apostolov. https://lab.ctbb.show/research/azure-devops-agent-interception
- npxconfuse: "From DEF CON Research to Automated Supply Chain Defense, finding npx confusion vulnerabilities with npxconfuse", Muhammad Mukhtar Mahmud. https://lab.ctbb.show/research/from-defcon-research-to-automated-supply-chain-defense-with-npxconfuse

Products named are examples, not targets. Fix status is as each article gave it.

## Citations

Lines marked `Note:` or `(general knowledge)` do not come from a source.
Payloads were not run against a live app, so verify them.

## Related skills

`bugbounty-source-review`, `bugbounty-binary`, `bugbounty-network-protocols`, `bugbounty-crypto-tls`
