# VibeGarmin

**Agentic playbook + toolkit for building polished, portable Garmin Connect IQ watch apps.**

VibeGarmin packages the process, hard-won platform knowledge, reusable scripts, and a compilable starter template from building and shipping real Garmin apps (see the reference implementation: [Garmin Music Assistant Remote](https://github.com/tangentloom/garmin-music-assistant)). Point your coding agent at this repo and it can scaffold a watch app, make it work across 107+ watches, connect it to a self-hosted backend safely, verify it, open-source it cleanly, and prepare it for the Connect IQ Store.

> Not affiliated with Garmin. Garmin, Connect IQ, fēnix, Forerunner, Venu and other device names are trademarks of Garmin Ltd.

## What is inside

| Path | What it gives you |
|---|---|
| [docs/PLAYBOOK.md](docs/PLAYBOOK.md) | End-to-end workflow from idea to polished portable app to public repo/store |
| [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md) | SDK, JDK 17, VS Code, device profiles, signing keys, Windows/macOS setup |
| [docs/MONKEYC.md](docs/MONKEYC.md) | Monkey C / Connect IQ cheatsheet, API 3.3+ patterns and real-world gotchas |
| [docs/PORTABILITY.md](docs/PORTABILITY.md) | Responsive layout, device tiers, per-device icons, memory, simulator matrix |
| [docs/DESIGN_POLISH.md](docs/DESIGN_POLISH.md) | Tiny-screen UX, MIP/AMOLED, buttons/touch, menus, settings, demo mode |
| [docs/BACKEND_BRIDGE.md](docs/BACKEND_BRIDGE.md) | Safe pattern for watch apps that need a self-hosted bridge/API |
| [docs/TESTING_DEPLOY.md](docs/TESTING_DEPLOY.md) | Compile matrix, simulator checks, stub bridge, MTP sideload, troubleshooting |
| [docs/SECRETS_AND_OPEN_SOURCE.md](docs/SECRETS_AND_OPEN_SOURCE.md) | Keeping secrets out of git and publishing a clean repo |
| [docs/PUBLISHING.md](docs/PUBLISHING.md) + [docs/STORE_RUNBOOK.md](docs/STORE_RUNBOOK.md) | Garmin Connect IQ Store process and hands-on submission runbook |
| [docs/CASE_STUDY_MUSIC_ASSISTANT.md](docs/CASE_STUDY_MUSIC_ASSISTANT.md) | How the reference app was built, ported, verified and published |
| [docs/DEVICE_SUPPORT.md](docs/DEVICE_SUPPORT.md) | The 107 color watch products in the API 3.3+ tier |
| [docs/FAQ.md](docs/FAQ.md) | Common questions (pricing, 1-bit watches, -300 timeouts, 174 vs 107 builds, etc.) |
| [skills/garmin-connect-iq/SKILL.md](skills/garmin-connect-iq/SKILL.md) | Agent skill: workflow, commands and guardrails for coding agents |
| [prompts/](prompts/) | Copy-paste prompts for new apps, portability, backends and store prep |
| [scripts/](scripts/) | Device inventory, manifest/icon sync, secret audit, build matrix, stub bridge |
| [templates/watch-app/](templates/watch-app/) | Minimal portable starter app with responsive UI, BehaviorDelegate, Menu2, App Settings |
| [AGENTS.md](AGENTS.md) | Repository guide for coding agents working in VibeGarmin |

## Quick start

### Start a new app

```bash
cp -r templates/watch-app my-watch-app
cd my-watch-app
git init -b main
# edit app ID + name, create a signing key (see template README), then:
python scripts/build_garmin.py --release --device fenix7x
python scripts/build_matrix.py --jobs 1 --release
```

### Use it with a coding agent

1. Give the agent access to this repo (or copy `skills/garmin-connect-iq/SKILL.md` and `docs/` into your project).
2. Start with [skills/garmin-connect-iq/SKILL.md](skills/garmin-connect-iq/SKILL.md) and [AGENTS.md](AGENTS.md).
3. Paste a prompt from [prompts/](prompts/) (for example `prompts/new-watch-app.md`) and describe what you want.
4. Require the agent to verify with real commands: compile, build matrix, simulator checks (with your permission), bridge tests, secret audit.

### Toolkit commands

```bash
# List installed device profiles and the API 3.3+ color tier
python scripts/inventory_devices.py --min-api 3.3 --color-only

# Update a project's manifest products + per-device launcher icons
python scripts/sync_watch_support.py --project my-watch-app --min-api 3.3 --version 0.1.0

# Compile every product in a project's manifest (sequential; retries transient crashes)
python scripts/build_matrix.py --jobs 1 --release

# Build a store .iq package containing all products
python scripts/build_garmin.py --export --release

# Audit a repo for common secrets before making it public
python scripts/audit_public_repo.py my-watch-app --history
```

(The build scripts are also copied inside `templates/watch-app/scripts/` so the template is standalone.)

## Verified baseline

These numbers come from the reference implementation and the starter template on Connect IQ SDK 9.3.1:

- **107 color watch products** at API 3.3+ (208×208 through 466×466, round and rectangular); excludes 1-bit monochrome Instinct/Descent and pre-2019 watches.
- **Reference app:** 107/107 products compile, store `.iq` export `BUILD SUCCESSFUL` (174/174 expanded device builds, ~2.9 MB), 27 bridge tests, verified in simulator across 218–454 px and on a physical fēnix 7X.
- **Starter template:** **107/107 products compile** in the full sequential build matrix (8–18 KB per build), with manifest/icon sync generating 107 products + 62 icon overrides.

## Requirements

- **Garmin Connect IQ SDK** (9.3.1 used for verification) with device profiles installed
- **Java 11+** (Temurin JDK 17 recommended)
- **Python 3.10+** for the toolkit/build scripts
- **OpenSSL** for generating a signing key
- Optional: VS Code + Garmin Monkey C extension, Docker for the reference bridge

## License

[MIT](LICENSE) © 2026 tangentloom
