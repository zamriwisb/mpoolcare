# Malaysia Pool Care: website mockup

Static HTML/CSS/JS prototype for the Malaysia Pool Care redesign. All body copy, prices
and contact values marked `data-dummy` are placeholders.

- `homepage-brief.md`: the brief
- `prototype/`: the mockup. Open `prototype/pages.html` for a list of every page.
- `tools/build_pages.py`: generates the inner pages (shared header, footer, product cards).
  The homepage (`prototype/index.html`) is hand-written.

## Run locally

```sh
python3 tools/build_pages.py        # regenerate inner pages after editing the script
cd prototype && python3 -m http.server 8765
# open http://localhost:8765/pages.html
```
