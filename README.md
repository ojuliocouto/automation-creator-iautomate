# Automation Creator by IAutomate

A Claude Code skill that plans and builds automations the IAutomate way: business-first requirements, a deliberate platform decision (n8n or Cloudflare Workers), a written plan, and a guided build with safety gates.

Built by [Júlio Couto](https://github.com/ojuliocouto), founder of **IAutomate**, for students of the IAutomate mentorship and Escola de Automação e I.A. The skill content is intentionally in Brazilian Portuguese, because that is the language it teaches in.

## What this is

- A **guided methodology**, not a template dump. The skill interviews you about the business problem, matches it against a catalog of battle-tested automation patterns (cart recovery, launch message sequences, sale webhooks, mass dispatch, lead routing, recurring reports, real-time alerts), decides the right platform with you, writes a plan, and only then builds.
- A **teacher**. Every decision comes with the reasoning. The goal is that you finish each automation knowing more architecture than when you started.
- **Safety-first by design.** n8n workflows are always created **deactivated**, and Workers are deployed in two steps (first without any automatic trigger, then the student enables it after testing); activation is a human act, after review. Every build is preceded by a dry-run showing exactly what will be created. Mass-messaging flows never trigger themselves.

## What this is NOT

- Not a library of ready-made workflows to import blindly. The catalog provides skeletons; the interview shapes them to your case.
- Not a hosted service. Everything runs on **your** infrastructure: your n8n instance, your Cloudflare account, your credentials, your machine.
- Not a substitute for reviewing what goes to production. The skill enforces review gates precisely because automation that messages real people deserves human eyes.

## How it works

1. **Interview**: trigger, data flow, volume, and the question that matters most: *what happens when it fails?*
2. **Catalog match**: your case is compared against proven patterns; if one fits, you start from its corrected-by-experience skeleton.
3. **Platform decision**: n8n vs Cloudflare Workers vs the hybrid pattern, with explicit criteria (this is the core lesson of the method).
4. **Written plan**: flow, components, credentials, error handling, test plan, definition of done.
5. **Approval gate**: nothing is built until you approve the plan.
6. **Guided build**: n8n workflows are created via API (always deactivated, after a dry-run); Workers are scaffolded and deployed via wrangler in two steps, with automatic triggers disabled until you approve the live test.
7. **Handover**: you get the links, the manual steps (review, test with your own data, activate), and the architecture lesson of the build.

## Prerequisites (onboarding)

Before first use you need:

| Requirement | Details |
|---|---|
| **Claude Code** | Installed and running ([docs](https://code.claude.com/docs)) |
| **git** | Used for installation below |
| **Python 3** | Used by the validation and deploy scripts. On macOS, install the Xcode Command Line Tools first (`xcode-select --install`); on Linux it usually ships with the system |
| **An n8n instance** | Cloud or self-hosted VPS. **Important: the public API this skill depends on is NOT available on the n8n Cloud free trial; it requires a paid Starter plan or a self-hosted instance.** Don't have one? The skill walks you through it (`references/setup-n8n.md`, covering n8n Cloud, Hostinger and DigitalOcean) |
| **n8n API key** | Settings → n8n API → Create API key, exported as environment variables `N8N_URL` and `N8N_API_KEY` |
| **Node.js 22+** (only for Workers builds) | Required by wrangler v4; install via nvm (guided in `references/setup-cloudflare.md`) |
| **Cloudflare account** (only for Workers builds) | Free tier is enough; guided setup in `references/setup-cloudflare.md` |

The skill checks your environment on first run and walks you through whatever is missing. You don't need to read the reference files yourself; the agent drives.

## Installation

```bash
git clone https://github.com/ojuliocouto/automation-creator-iautomate.git ~/.claude/skills/automation-creator-iautomate
```

Then, inside Claude Code, ask for an automation ("quero criar uma recuperação de carrinho") or invoke it directly:

```
/automation-creator-iautomate
```

## Repository layout

```
SKILL.md                          Main flow: interview, gates, build rules
references/
  catalogo.md                     Pattern catalog (the IAutomate playbook)
  decisao-plataforma.md           n8n vs Workers decision criteria
  n8n.md                          n8n build conventions + API deploy
  workers.md                      Workers build conventions + wrangler deploy
  setup-n8n.md                    Zero-to-instance guide (Cloud, Hostinger, DigitalOcean)
  setup-cloudflare.md             Zero-to-Worker guide
scripts/
  validar_credencial.py           Connection/credential preflight
  deploy_n8n.py                   Dry-run + create workflow (always deactivated)
templates/
  plano.md                        The plan document every build starts from
  workflow-exemplo.json           Real n8n workflow reference (node types and versions)
LICENSE                           MIT
```

## Security

- **No secrets in this repository.** All examples use placeholders (`seudominio.com.br`, `PREENCHER_APOS_CRIAR`).
- Your credentials live in **environment variables** on your machine and in the **n8n credential vault** / **Cloudflare secrets**, never in workflow JSON, code or chat.
- Deploy scripts validate credentials with a real API call before acting, show a dry-run, and require explicit confirmation: typed in a terminal, or the `--confirmado-pelo-aluno` flag, which an agent may only use after you approve in chat. Everything is created **deactivated**.
- Treat your `N8N_API_KEY` like a password. If it leaks, revoke it in Settings → n8n API.

## License

MIT. You may use, adapt and share. Attribution to IAutomate is appreciated when redistributing teaching material derived from this method.
