# Malaysia Pool Care: website mockup

Static HTML/CSS/JS prototype for the Malaysia Pool Care redesign. All body copy, prices
and contact values marked `data-dummy` are placeholders.

- `homepage-brief.md`: the brief
- `docs/`: the mockup, published by GitHub Pages at https://mpoolcare.dev-aplikasiniaga.com/
  (`docs/pages.html` lists every page).
- `tools/build_pages.py`: generates the inner pages (shared header, footer, product cards).
  The homepage (`docs/index.html`) is hand-written.

## Run locally

```sh
python3 tools/build_pages.py        # regenerate inner pages after editing the script
cd docs && python3 -m http.server 8765
# open http://localhost:8765/pages.html
```
