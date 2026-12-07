# Site

Static site for the study. Build: `npm ci && npm run build` (writes `dist/` with `index.html`, `404.html` and `data.json`), then `npm run check` to compare every projected field back to `claims.json` and `results/`. Exports are checked with `python3 website/tools/check_export.py <file>` from the repository root.
