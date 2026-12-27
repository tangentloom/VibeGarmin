# Garmin Connect IQ Store submission runbook (generic)

Use this when you are ready to publish a Garmin app built with VibeGarmin. Replace `<...>` placeholders with your app/repo details. The reference app (`tangentloom/garmin-music-assistant`) has a concrete filled-in example of this runbook in its `docs/STORE_RUNBOOK.md`.

## 0. Pre-flight

- [ ] Garmin account ready; developer registration completed at <https://apps.garmin.com/en-US/developer/upload> (18+)
- [ ] Repo pulled/clean; `audit_public_repo.py <repo> --history` clean
- [ ] Signing key present locally (`garmin/keys/developer_key.der`) and backed up securely (never committed)
- [ ] Production app ID confirmed in `garmin/manifest.xml` (forks: new UUID)
- [ ] `version` in manifest is the intended release version
- [ ] Hosted privacy policy URL ready (e.g. GitHub blob/Pages for `docs/PRIVACY.md`)
- [ ] Support/contact URL and email ready
- [ ] Watch tested: demo mode, real backend/App Settings, physical device
- [ ] Store assets reviewed

## 1. Verify and build

```bash
cd <repo>

# Backend tests (if the project has a bridge)
python -m pytest bridge/tests -q --disable-warnings

# Compile every manifest product sequentially
python scripts/build_matrix.py --jobs 1 --release

# Store package
python scripts/build_garmin.py --export --release
# -> garmin/bin/<app-slug>.iq
```

Confirm:

- [ ] Export ends with `BUILD SUCCESSFUL` and all device builds (manifest products expand to more device builds; e.g. 107 → 174)
- [ ] `.iq` exists and is recent
- [ ] Manifest lists the intended products, `minSdkVersion`, and `version`
- [ ] For updates: version bumped, app ID + signing key unchanged

## 2. Assets

| Asset | Spec | File |
|---|---|---|
| Cover/app icon | 500×500 px sRGB, solid background, no Garmin branding | `store-assets/icon-500.png` |
| Hero | 1440×720 px | `store-assets/hero-1440x720.png` |
| Screen images | JPG/GIF/PNG, commonly ~150 KB each | `store-assets/screenshots/*.png` |
| On-device icon (optional) | 128×128 px | `store-assets/on-device-icon-128.png` |

- [ ] Assets match current UI
- [ ] Icon has no Garmin logos/trademarks/text
- [ ] Files fit upload limits

## 3. Host the privacy policy

- Use GitHub blob URL for `docs/PRIVACY.md`, GitHub Pages, or your own site.
- [ ] Open the URL in a private browser window to confirm it is public
- [ ] Confirm the support/contact URL works

## 4. Register / upload

1. Go to <https://apps.garmin.com/en-US/developer/upload>, sign in, complete developer registration if prompted.
2. Pricing: **Free** needs no merchant onboarding. Paid apps need Garmin merchant onboarding (annual fee, reported US$100/year, + revenue share).
3. Upload `garmin/bin/<app-slug>.iq`; wait for validation.
4. Install your own preview build and verify demo + configured modes on a watch.

## 5. Listing copy template

- **App name:** `<App Name>` (avoid Garmin branding; don't imply endorsement)
- **Category:** `<Music / Utilities / Health & Fitness / ...>`
- **Description:**

  > <One sentence: what the watch app does.>
  >
  > Requires <self-hosted backend / account / hardware> and the companion open-source <bridge/helper> (<repo URL>). Enter your <URL/token/settings> in Garmin Connect → Devices → Apps → <App Name> → Settings. Without configuration, the app runs in interactive demo mode so you can explore the screen.
  >
  > Supports <N> color Garmin watches (Connect IQ API 3.3+). Not affiliated with Garmin.

- **Privacy policy URL:** `<hosted URL>`
- **Support/contact URL:** `<issues URL / email>`
- **Supported devices/languages:** auto from `.iq`; English only unless localized
- **Pricing:** Free
- **Cover/hero/screenshots:** upload from `store-assets/`
- **Review notes:**

  > This app has no developer-operated backend and collects no analytics. On launch with no configuration it runs an interactive local demo mode (sample data; controls and menus work locally). Live mode requires the user to run the open-source companion on their own server and enter <settings> in Garmin App Settings. The app then polls only while visible and sends commands over HTTPS to the user's endpoint. Privacy policy: <URL>.

- [ ] Name/description avoid implying official Garmin/third-party endorsement
- [ ] Description clearly states backend requirement + demo mode
- [ ] Review notes explain how to test without a backend

## 6. Submit and review

1. Submit for review. App stays private while pending; you can preview/download your build.
2. Monitor portal/email (days to ~2 weeks reported).
3. If changes requested/rejected: read the exact reason, fix code/listing/assets, bump version if `.iq` changed, re-export, upload, resubmit.
4. Common issues: unclear functionality/requirements, missing privacy policy, trademark/branding, screenshots not matching app, settings not testable.

## 7. Beta app (recommended)

1. Generate an alternate app ID UUID (VS Code UUID creator or any UUID generator).
2. Temporarily set the beta ID in `garmin/manifest.xml`.
3. `python scripts/build_garmin.py --export --release`.
4. Upload with **Beta App** checked (visible only to you; update freely).
5. Test App Settings + Garmin Connect/Express integration on your watches.
6. Restore production app ID, export, upload **without** Beta App.

## 8. After approval

- Install from Connect IQ Store; confirm listing loads.
- Tag release and push to both remotes:

  ```bash
  git tag v0.1.0
  git push origin v0.1.0
  git push server v0.1.0
  ```

- Record store URL/approval date/version in your notes/journal.
- Updates: bump `version`, re-export `.iq`, upload to same listing, add release notes, review.

## 9. Pitfalls

- **App ID:** never change production ID between updates; forks need their own UUID.
- **Signing key:** back up `.pem` + `.der`; losing them prevents updates under the same identity.
- **`version`:** bump in manifest every release.
- **Compiler crash:** parallel builds occasionally fail; rebuild sequentially (`build_matrix.py` retries).
- **Manifest products vs device builds:** 107 → 174 is expected.
- **Settings:** App Settings override compile-time `Config.mc`; store builds must not depend on hardcoded secrets.
- **Demo mode:** reviewers can't reach your backend; keep demo mode working and document it in review notes.
- **Trademarks:** no Garmin branding in icon/name; describe compatibility only.
