Prepare my Garmin watch app for public release and Connect IQ Store submission using VibeGarmin.

Project path: <path>
Public repo name: <owner/repo>
License: <MIT etc.>

Read docs/SECRETS_AND_OPEN_SOURCE.md, docs/PUBLISHING.md, docs/STORE_RUNBOOK.md, and the reference repo tangentloom/garmin-music-assistant. Then:

1. Audit for secrets and private data: run python scripts/audit_public_repo.py <path> --history; remove/rotate any leaked tokens; verify .gitignore covers keys, Config.mc, .env, bin outputs.
2. Sanitize docs/scripts to generic placeholders and create a fresh single-commit history for the public repo if private history contains hostnames/credentials.
3. Ensure store readiness: manifest version/products/minSdkVersion, per-device icons, App Settings + demo mode, privacy policy doc, README with hero/screenshots, store assets (500x500 cover icon, 1440x720 hero, screenshots under limits).
4. Run tests + full build matrix + .iq export (`python scripts/build_garmin.py --export --release`) and record exact results.
5. Produce the listing copy, review notes, hosted privacy-policy URL, and a completed checklist from docs/STORE_RUNBOOK.md.
6. Do not upload to Garmin or make a repo public without my explicit confirmation.
