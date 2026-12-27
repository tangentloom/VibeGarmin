# Secrets hygiene and open-sourcing a Garmin app

## Keep secrets out of git

`.gitignore` in the template covers:

```gitignore
.env
.env.*
*.der
*.pem
*.key
developer_key*
secrets/
garmin/keys/
garmin/source/Config.mc
garmin/bin/
garmin/*.prg
garmin/*.iq
```

Never commit:

- Garmin signing keys (`developer_key.pem`, `developer_key.der`)
- `garmin/source/Config.mc` (compile-time URL/token defaults)
- `.env` files with bridge/backend tokens
- Provider cookies/tokens, passwords, `access.local.md`
- Screenshots or logs containing tokens/cookies

## Audit before publishing

```bash
python scripts/audit_public_repo.py <repo> --history
```

Checks sensitive tracked filenames, private key blocks, common token formats, literal secret assignments, and (with `--history`) sensitive files in git history. Placeholders like `replace-with-...` are ignored. Add project-specific patterns with `--patterns-file` (e.g. your tailnet hostname, personal email, LAN IP).

## Sanitizing an existing private repo

If private history contains hostnames, LAN IPs, emails, personal paths, or deployment notes, do **not** just make the repo public. Instead:

1. Keep the private repo private (rename it, e.g. `my-app-private`) for deployment/secrets.
2. Copy only generic files to a new folder.
3. Write fresh public docs/scripts with placeholders (`https://bridge.example.com`, `you@example.com`, `/path/to/data`).
4. `git init -b main`, single clean commit, create a new public repo, push.
5. Optionally mirror the public repo on your server/backup share.
6. Verify with `audit_public_repo.py --history` and by viewing the GitHub file list/history.

For the reference app: private repo renamed `garmin-music-assistant-private`; public sanitized repo `garmin-music-assistant` has a single initial commit and a separate mirror.

## What makes a good public repo page

- **README:** clear title/tagline, hero image, feature bullets, architecture diagram, compatibility summary, quick start (server + watch), screenshots, docs links, license, disclaimer/trademarks.
- **Docs:** architecture, self-hosting runbook, compatibility list, privacy policy, store publishing guide + runbook, research/case-study notes.
- **Store assets:** `store-assets/` with 500×500 cover icon, 1440×720 hero, screenshots.
- **Examples/templates:** `.env.example`, `Config.example.mc`, compose files with placeholders.
- **License:** MIT/Apache-2.0 etc. (MIT used for VibeGarmin and the reference app).
- **Security:** `SECURITY.md` with private reporting instructions; no secrets in issues.
- **Mirrors/backups:** private GitHub + server mirror; public repo mirrored if desired.

## Signing key backup

- Keep `developer_key.pem` and `.der` outside git.
- Back up to a password manager (e.g. Vaultwarden secure note) and/or a root-only backup folder on your server (`chmod 700` dir, `600` files) with checksum verification.
- Losing the key means future store updates need a new signing identity.
