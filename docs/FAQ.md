# FAQ

**What is VibeGarmin?**
A public knowledge base + toolkit for building polished, portable Garmin Connect IQ watch apps with coding agents. It includes the playbook, platform gotchas, reusable scripts, a starter template, agent skill/prompts, and a store submission runbook.

**Is this an app?**
It is a toolkit and guide. The `templates/watch-app` folder is a minimal compilable watch app you can copy to start a project. The reference app ([garmin-music-assistant](https://github.com/tangentloom/garmin-music-assistant)) is a full worked example.

**What language are Garmin watch apps written in?**
Monkey C, using the Garmin Connect IQ SDK. It is not Swift/Kotlin/JS; Garmin apps compile to `.prg`/`.iq` binaries.

**Which watches are supported by default?**
API 3.3+ color watches: 107 products, from 208×208 to 466×466, round and rectangular. That excludes 1-bit monochrome Instinct/Descent models and pre-2019 watches. Use `scripts/sync_watch_support.py` to choose another tier.

**Why not include 1-bit monochrome watches?**
They have 1-bit contrast, tiny screens, and ~98–128 KB memory; they need a separate design and careful testing. The toolkit can include them with `--include-mono`, but expect extra polish work.

**Why do Garmin fonts look different on different watches?**
Built-in font constants are device-scaled. Using `FONT_LARGE`/`FONT_SMALL` on AMOLED produced overlapping text in the reference app. Keep font constants small and scale positions as fractions of width/height.

**Why does my watch time out (`-300`) on a LAN/tailnet URL?**
Garmin Connect's request proxy needs a publicly reachable HTTPS endpoint with a trusted certificate. LAN and tailnet-only URLs can work in a phone browser but time out from the watch. Use Tailscale Funnel or a public reverse proxy, and expose only the token-protected bridge.

**Do I need a backend?**
Only if your app needs a service that requires credentials, private networking, or heavy API work. Pure local apps (timers, calculators, settings-driven tools) need no bridge. See `docs/BACKEND_BRIDGE.md`.

**How do I make an app store-ready?**
Use Garmin App Settings for configuration (no hardcoded secrets), add an interactive demo/empty state, provide a hosted privacy policy, generate store assets (500×500 icon, 1440×720 hero, screenshots), build the `.iq` with `scripts/build_garmin.py --export --release`, and follow `docs/STORE_RUNBOOK.md`.

**Does publishing cost money?**
Free apps need no merchant onboarding/program fee. Paid apps require Garmin merchant onboarding (annual fee reported as US$100/year plus revenue share). Confirm current terms on Garmin's Monetization page.

**Why is the `.iq` 174 device builds when my manifest lists 107 products?**
The compiler expands product aliases/variants to individual device builds inside the package. Both numbers are expected.

**Why does the compiler sometimes crash with "A critical error"?**
It is a transient Monkey C compiler issue under parallel builds. Rebuild sequentially; `build_matrix.py` retries failures once.

**Can I use the reference app's bridge for my own app?**
Use it as an architecture example. Each app should have its own bridge/token and App Settings; don't reuse someone else's tokens or public endpoints.

**What license does VibeGarmin use?**
MIT. Apps you build with it can use any license you choose (MIT recommended for friends/open source).

**Is this affiliated with Garmin?**
No. Garmin, Connect IQ, fēnix, Forerunner, Venu and other device names are trademarks of Garmin Ltd.
