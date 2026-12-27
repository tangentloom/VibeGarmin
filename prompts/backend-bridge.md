Design and build the self-hosted backend + watch integration for my Garmin app using VibeGarmin.

What the watch should show/control: <describe>
Service/API it must reach: <Music Assistant, Home Assistant, Plex, custom API, ...>
Where it will run: <Docker host / VM / NAS / laptop>

Read docs/BACKEND_BRIDGE.md, docs/ARCHITECTURE patterns in the reference repo (tangentloom/garmin-music-assistant), docs/DESIGN_POLISH.md, and docs/TESTING_DEPLOY.md. Then:

1. Keep the watch dumb: a small token-protected HTTPS bridge returns a compact state document and accepts simple commands via query parameters (no JSON request bodies).
2. Use the official client/SDK for the backend service, reconnect in the background, and expose only /healthz + bearer-protected /api/v1/*.
3. Ensure the watch reaches it through a publicly reachable HTTPS endpoint with a trusted cert (Tailscale Funnel or reverse proxy); document the setup and firewall exposure.
4. Add Garmin App Settings for bridge URL/token with compile-time fallback, plus an interactive demo mode when unconfigured.
5. Write bridge tests (API contract + service logic), a stub bridge for local simulator work, and verify health/state/commands live without printing tokens.
6. Document deploy, rotate-token, rollback, and privacy policy.

Never print or commit tokens/cookies. Ask before deploying to a live server or changing public exposure.
