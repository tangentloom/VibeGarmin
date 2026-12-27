# Backend/bridge pattern for watch apps

Many useful watch apps need a service that the watch cannot or should not call directly: it needs credentials, lives on your LAN, aggregates data, or returns large responses. The safe, reusable pattern is a small **bridge**.

## Architecture

```text
Watch app (Connect IQ)
   │  HTTPS + Bearer token (through Garmin Connect proxy)
   ▼
Public HTTPS endpoint (Tailscale Funnel / reverse proxy with trusted TLS)
   │
   ▼
Bridge (FastAPI/similar, small, token-protected)
   │  official client/SDK, long-lived token, WebSocket if available
   ▼
Your service (Music Assistant, Home Assistant, Plex, custom API, ...)
```

- The watch only knows two things: bridge URL + bridge token.
- The bridge holds service credentials and formats a **tiny state document** for the watch.
- Commands use query parameters (`?action=...`) and simple POST/GET; responses are small JSON.

## Critical Garmin network facts

1. **HTTPS with trusted certificate is mandatory** on real watches (`-1001 SECURE_CONNECTION_REQUIRED` for HTTP).
2. **The endpoint must be publicly reachable.** LAN-only and tailnet-only URLs can load in a phone browser yet time out (`-300`) from the physical watch via Garmin Connect's proxy. Tailscale Funnel (public HTTPS on allowed ports 443/8443/10000) or a public reverse proxy solved this for the reference app.
3. **Keep exposure narrow:** expose only the bridge (`/healthz` + bearer-token `/api/v1/*`). Do not expose the backend UI.
4. **Garmin Connect is the proxy:** the paired phone must be online with Garmin Connect; phone-side VPN is not required for the HTTPS request itself.
5. Use a long random bridge token (e.g. `openssl rand -hex 32`) and compare in constant time. Never log tokens.

## Bridge design checklist

- [ ] `/healthz` public, returns only status booleans + version (no secrets).
- [ ] `/api/v1/*` requires `Authorization: Bearer <BRIDGE_TOKEN>`; 401 on mismatch.
- [ ] Compact state endpoint with only fields the watch draws (clamped/truncated strings).
- [ ] Command endpoints map to official service methods; wait briefly for state to settle; return fresh state.
- [ ] Selection rules explicit (e.g. visible + available + not hidden; playing > paused > idle > name).
- [ ] Flat error JSON `{"ok":false,"error":"...","code":"..."}` with clear HTTP codes (400/401/404/502/503).
- [ ] Reconnect loop with short backoff; startup refuses empty tokens.
- [ ] Config via `.env` (mode 600), never committed; compose file + `.env.example` documented.
- [ ] Tests: API contract tests with a fake gateway + service formatting/selection tests.
- [ ] Optional stub bridge for local simulator/UI work (plain HTTP localhost only; real watches require HTTPS).

## Watch side: settings + demo mode

- `resources/properties.xml`: e.g. `bridge_url` (string, default empty), `bridge_token` (string, default empty).
- `resources/settings.xml`: URL setting (`type="url" required="true"`), token setting (`type="password" required="true"`).
- Resolver module: read properties; fall back to compile-time `Config.mc` only if present; validate HTTPS URL + non-empty token; trim spaces/trailing slashes.
- `AppBase.onSettingsChanged()` reloads config and reconnects.
- **Demo mode** when unconfigured: local sample state, working play/pause/next/prev/menus, footer explaining where to enter settings. This makes the app testable by store reviewers and new users.
- On error: keep last good state with an offline hint; if no state, show error + checklist.

## Deployment example

```yaml
services:
  my-bridge:
    build: ./bridge
    restart: unless-stopped
    network_mode: host          # if the backend is host-networked on loopback
    env_file: .env
    command: [uvicorn, app.main:app, --host, 127.0.0.1, --port, "8787"]
```

```bash
tailscale funnel --bg --https=10000 http://127.0.0.1:8787
tailscale funnel status
```

Reference implementation: [Garmin Music Assistant Remote](https://github.com/tangentloom/garmin-music-assistant) (`bridge/` FastAPI app, 27 tests, App Settings + demo mode, quick picks, deployment runbook).

## Privacy

If the app talks to a network service, add a privacy policy: what the app stores (bridge URL/token in Garmin app properties), what it sends (only to the user's bridge), and that the developer collects nothing. Host it publicly for the store listing.
