# Publishing to the Garmin Connect IQ Store

Process overview. For the hands-on checklist and ready-to-paste listing copy, see [STORE_RUNBOOK.md](STORE_RUNBOOK.md). Garmin's portal/terms can change; confirm details at upload time.

## 1. Developer account and fees

- Register/sign in at the Garmin Developer portal with a Garmin account (18+, accept Connect IQ Developer Agreement).
- **Free apps:** no merchant onboarding or program fee required.
- **Paid apps:** require Garmin merchant onboarding, an annual non-refundable program fee (reported **US$100/year**), and Garmin's revenue share/terms. See <https://developer.garmin.com/connect-iq/monetization/>.
- Upload portal: <https://apps.garmin.com/en-US/developer/upload>

## 2. Store-readiness requirements

Before submitting, the app should have:

- **Unique app ID** (32-hex UUID) in `garmin/manifest.xml`; keep it stable for updates. Forks publishing separately must generate their own.
- **Manifest:** `minSdkVersion`, full `<iq:products>` list, `version`, `launcherIcon`, app name.
- **Per-device launcher icons** (30–70 px) generated via `sync_watch_support.py`.
- **Garmin App Settings** for user configuration (no hardcoded server/token in public builds).
- **Demo/empty state** so reviewers and new users can use the app without your backend.
- **Privacy policy** hosted at a public URL.
- **Support URL/contact**.
- **Store assets:** 500×500 sRGB cover icon, 1440×720 hero, screen images under upload limits.
- **Tested** on real hardware and/or simulator; compile matrix/export passing.

## 3. Build the `.iq`

```bash
python scripts/build_garmin.py --export --release
# -> garmin/bin/<app-slug>.iq
```

Or VS Code: **Monkey C: Export Project** → select all products → Finish. The `.iq` bundles signed binaries for every manifest product. Keep the signing key and app ID for updates; bump `version` each submission.

## 4. Store assets

Garmin brand guidelines (<https://developer.garmin.com/brand-guidelines/connect-iq/>):

| Asset | Spec |
|---|---|
| Cover/app icon | **500×500 px**, sRGB, solid non-black/non-transparent background, ~10 px padding, no Garmin branding/clip art/text |
| Hero image | **1440×720 px** |
| Screen images | JPG/GIF/PNG, commonly ~150 KB per image limit |
| On-device icon (optional) | **128×128 px**, sRGB |

## 5. Upload, listing and review

1. Upload the `.iq`; Garmin validates the package.
2. Fill listing: name, description (state backend requirement + demo mode), category, supported devices/languages (auto from `.iq`), privacy policy URL, support/contact, pricing, screenshots/icon/hero, and **review notes** explaining how to test without your backend.
3. Submit. While pending the app is not public; you can preview/download it yourself.
4. Review guidelines cover content, performance/battery, no broken functionality, IP/trademarks, privacy, and support. Recent reports put review time from days up to roughly two weeks.
5. Handle feedback: fix, bump version, re-export, resubmit.

## 6. Beta testing

- Generate an alternate app ID UUID for the beta build.
- Upload the beta `.iq` with the **Beta App** checkbox; visible only to you, update freely.
- Test App Settings, Garmin Connect/Express integration, demo/configured modes on your devices.
- Switch back to the production app ID, export, upload **without** Beta App checkbox.

## 7. Updates and maintenance

- Bump `version`, re-export `.iq`, upload to the same listing, add version notes, submit review.
- Keep same app ID and signing key; tag releases in git (`v0.1.0`) and push to remotes.
- Record store URL/approval date in your project notes.

## 8. Risks specific to user-hosted apps

- Reviewers cannot reach your bridge: **demo mode + clear review notes are essential**.
- Trademarks: no Garmin branding in name/icon; describe compatibility, don't imply endorsement. If your app integrates with another product, describe it as a companion, not official.
- Privacy: say exactly what is stored/sent and where; link a hosted privacy policy.
- Battery: keep visible-only polling; avoid background services unless justified.

## 9. Pre-submission checklist

- [ ] Developer account registered, in good standing
- [ ] Production app ID confirmed (forks: new UUID)
- [ ] `version` bumped in manifest
- [ ] `scripts/build_matrix.py --jobs 1 --release` passes all products (or `.iq` export succeeds)
- [ ] `scripts/build_garmin.py --export --release` produces `.iq`
- [ ] Backend tests pass (if any)
- [ ] App tested on a physical watch: state, controls, menu, App Settings, demo mode
- [ ] Privacy policy hosted publicly
- [ ] Support URL/contact ready
- [ ] Store assets fit current upload specs
- [ ] Description mentions self-hosted backend + demo mode; trademarks disclaimer
- [ ] Review notes explain demo mode/no developer backend
- [ ] Beta build tested (optional)
- [ ] `audit_public_repo.py --history` clean; no keys/`Config.mc`/`.env` tracked
