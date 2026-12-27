# AGENTS.md — guide for coding agents working with VibeGarmin

VibeGarmin is a knowledge repo + toolkit for building Garmin Connect IQ watch apps with an agent. Follow these rules when working in this repo or in a project generated from `templates/watch-app`.

## Start here

1. Read `skills/garmin-connect-iq/SKILL.md`.
2. Read `docs/PLAYBOOK.md` and the relevant topic doc (`PORTABILITY.md`, `BACKEND_BRIDGE.md`, `TESTING_DEPLOY.md`, `STORE_RUNBOOK.md`).
3. Inspect the existing project (`manifest.xml`, source, resources, scripts) before changing anything.

## Work rules

- **Plan first, verify with commands.** Every claim about compatibility, memory, or store readiness must come from a build/test run, not a guess.
- **Desktop gate:** do not move the mouse, send keystrokes, focus windows, launch GUI apps, or capture screenshots unless the user explicitly approves that interaction for the current task. Prefer headless CLI, simulator-less compilation, stub servers, and tests.
- **Secrets:** never commit signing keys (`*.der`, `*.pem`), `Config.mc`, `.env`, tokens, cookies, or `access.local.md`. Run `python scripts/audit_public_repo.py <repo> --history` before publishing.
- **Public-app defaults:** for apps meant for other people, never hardcode a server URL/token. Use Garmin App Settings (`properties.xml` + `settings.xml`) with compile-time fallback for developer builds, and provide a working demo/empty state so reviewers can use the app without your backend.
- **Portability:** use `BehaviorDelegate` (`onSelect`, `onNextPage`, `onPreviousPage`, `onMenu`, `onBack`) and `Menu2`, not raw key codes. Scale layout as fractions of `dc.getWidth()`/`dc.getHeight()`. Keep built-in font constants small (Garmin fonts are device-scaled; larger constants overflow on AMOLED). Test/compile small, 128 KB, rectangular, and large profiles.
- **Store packaging:** manifest needs `minSdkVersion`, a full `<iq:products>` list, `version`, and per-device launcher icon sizes. Use `sync_watch_support.py` and `build_matrix.py`; build `.iq` with `build_garmin.py --export --release`.
- **Compiler flake:** the Monkey C compiler occasionally reports a "critical error" under parallel builds. Rebuild sequentially; `build_matrix.py` retries failures once.
- **Polling/battery:** poll only while the view is visible; stop timers in `onHide()`/`onStop()`. Avoid background services unless the app truly needs them.
- **Privacy:** if the app talks to a network service, include a privacy policy and document what leaves the watch.

## Useful commands

```bash
python scripts/inventory_devices.py --min-api 3.3 --color-only
python scripts/sync_watch_support.py --project <dir> --min-api 3.3 --version 0.1.0
python scripts/build_garmin.py --release --device fenix7x
python scripts/build_matrix.py --jobs 1 --release
python scripts/build_garmin.py --export --release
python scripts/audit_public_repo.py <dir> --history
python -m pytest bridge/tests -q   # in projects with a bridge
```

## When to ask the user

Ask before: changing the support tier (API level / device count), changing the app ID or version, taking over the desktop/simulator, publishing/making a repo public, choosing a license, or deleting data. Prefer concrete options with a recommendation.
