Port my existing Garmin Connect IQ watch app to be polished and portable using VibeGarmin.

Project path: <path>
Current target: <watch / API / screen size>
Desired tier: <e.g. all 107 color watches API 3.3+>

Read skills/garmin-connect-iq/SKILL.md, docs/PORTABILITY.md, docs/MONKEYC.md, and docs/DESIGN_POLISH.md first. Then:

1. Audit the project: manifest minSdkVersion/products/version, hardcoded coordinates/fonts/key codes, icon sizes, memory use, API usage, missing App Settings/demo/error states.
2. Refactor layout to fractions of dc.getWidth()/dc.getHeight(); keep font constants small and step down on screens under 250 px tall; use BehaviorDelegate + Menu2 for input/menus.
3. Run python scripts/sync_watch_support.py --project <path> --min-api 3.3 --version <version> to update manifest products and per-device icons.
4. Compile representative profiles (small 218, 128 KB fr245, rectangular venusx1/venusq2, large fr965) and run the full build matrix sequentially (scripts/build_matrix.py --jobs 1 --release); retry any transient compiler crash.
5. Report concrete results: products compiled, binary sizes/memory, remaining risks, and anything that needs simulator or physical-watch testing (ask before using the desktop/simulator).

Do not commit secrets or change the app ID without asking.
