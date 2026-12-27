# Contributing

Contributions are welcome: new gotchas, better portability patterns, scripts, or docs.

1. Fork/branch and make focused changes.
2. If you change the starter template, verify it compiles:

   ```bash
   cd templates/watch-app
   # create/place a signing key in garmin/keys/ (gitignored)
   python scripts/build_garmin.py --release --device fenix7x
   python scripts/build_matrix.py --jobs 1 --release
   ```

3. If you change scripts, test them from the repo root:

   ```bash
   python scripts/inventory_devices.py --min-api 3.3 --color-only
   python scripts/sync_watch_support.py --project templates/watch-app --min-api 3.3 --dry-run
   python scripts/audit_public_repo.py .
   ```

4. Never commit keys, tokens, `Config.mc`, or `.env`.
5. Update docs (`docs/` / `README.md`) when behavior or commands change.
