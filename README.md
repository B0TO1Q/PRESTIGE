# Prestige Plumbing Werks: website rebuild

A 108-page replacement for prestigeplumbingwerks.com: four-tap booking on the homepage, service and town pages at the same URLs as the current site, and full SEO markup.

**Preview:** https://b0to1q.github.io/PRESTIGE/
This preview is set to `noindex` so Google won't list it alongside the real site.

## Layout
- Repo root: the built, minified site that GitHub Pages serves
- `source/src/index.html`: homepage source (booking flow, motion)
- `source/gen/content.py`: all service, town, FAQ and review content
- `source/gen/build.py`: builds every page
- `source/gen/migrated_pages.py`: blog, team, careers and legal pages, from `source/migrate/migrated.json`
- `source/migrate/`: `mirror.py` downloads the live site (run by the Mirror workflow), `migrate.py` turns it into clean data
- `source/LAUNCH-CHECKLIST.md`: what's needed before going live
- `.github/workflows/pages.yml`: downloads Prestige's photos into `assets/img` and publishes the site

## Rebuild
    # preview build (noindex, served from /PRESTIGE/)
    PPW_STAGING=1 PPW_BASE=/PRESTIGE/ python3 source/gen/build.py
    # production build (indexable, served from the domain root)
    python3 source/gen/build.py

Then minify `out/` into the repo root:

    npx html-minifier-terser --input-dir out --output-dir . --file-ext html \
      --collapse-whitespace --conservative-collapse --remove-comments --minify-css true --minify-js true
    cp -r out/assets out/robots.txt out/sitemap.xml .

All links are relative, so the same build works on the GitHub preview and on the real domain.
