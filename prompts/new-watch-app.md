Build a new Garmin Connect IQ watch app for me using VibeGarmin.

Idea: <describe the app, the problem it solves, and what the watch screen should show>
Target watches: <my watch model, or "all color watches API 3.3+">
Network/backend: <none, or describe the service/API it must reach>
Publishing: <personal sideload only, or public repo + Connect IQ Store>

Start by reading skills/garmin-connect-iq/SKILL.md, docs/PLAYBOOK.md, and the relevant docs (PORTABILITY.md, BACKEND_BRIDGE.md, DESIGN_POLISH.md, TESTING_DEPLOY.md). Then:

1. Propose a small, glanceable design (one main screen + menus) and list the files/plan.
2. Scaffold from templates/watch-app, set a new app ID/name, and create a local signing key (gitignored).
3. Implement the responsive UI with BehaviorDelegate + Menu2 and App Settings if useful.
4. Run scripts/sync_watch_support.py for the 107-product API 3.3+ tier, compile small/128KB/rectangular/large profiles, and run the full build matrix sequentially.
5. Verify layout reasoning at 218, 240, 260, 280, 390, 454, and rectangular sizes; ask me before opening any GUI/simulator.
6. Summarize what works, what was verified, and how to install on my watch.

Never commit keys, Config.mc, .env, or tokens. Ask me before changing support tier, app ID, or making anything public.
