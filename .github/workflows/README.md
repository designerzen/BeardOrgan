# GitHub Actions Workflows (`.github/workflows/`)

| Workflow | Trigger | Purpose |
|---|---|---|
| [`ci.yml`](ci.yml) | Every push & PR | Runs Python 3.11 & 3.12 test matrix, bundles presets, generates & verifies manufacturing files, checks SVGs/JSON/JS/Python syntax, verifies `SHA256SUMS.txt` |
| [`artifacts.yml`](artifacts.yml) | Push to `main`/`master`, `v*` tags, manual | Compiles **Universal `.hex` (V1+V2)** & **V2 `.hex`** firmware, exports 2× high-DPI PNG schematics, packages `beard-organ-manufacturing-pack.zip` & `beard-organ-complete.zip`, uploads 5 Actions artifacts, and publishes **GitHub Releases** on `v*` tags |
| [`pages.yml`](pages.yml) | Push to `main`/`master`, releases, manual | Builds firmware + stages `web/`, diagrams, HarmonEasy config, and downloadable artifacts into `_site/` and deploys to **GitHub Pages** |
