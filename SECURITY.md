# Security

VibeGarmin is documentation, scripts, and a template; it runs nothing on your behalf.

## Never commit secrets

- Signing keys: `garmin/keys/*`, `*.der`, `*.pem`, `*.key`
- App/server config: `Config.mc`, `.env`, `.env.*`, `secrets/`
- Credentials: tokens, cookies, passwords, `docs/access.local.md`

The template `.gitignore` covers these. Before publishing any repo, run:

```bash
python scripts/audit_public_repo.py <repo> --history
```

## Reporting

For security issues in a project built from this template, use that project's private vulnerability reporting. For VibeGarmin itself, open a private security advisory on the repository.
