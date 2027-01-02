# PDF border review

The existing production HTML, service worker and static assets are pinned in
`prepare_current_print.py` and `print-snapshot-hashes.json`. Run from
`web-preview`:

```sh
python3 prepare_current_print.py
node build.mjs
```

The builder stops if the live source changes. Review and repin deliberately;
never deploy a partially recovered snapshot. The overlay adds real SVG strokes
at print time, independent of background printing. Screen previews are
unchanged. Half-page output prints two copies, each with its own frame.

The browser test uses a local static server, synthetic programs, Chromium and
Poppler. It checks the first and last PDF pages for visible colored strokes and
checks that the final synthetic row survives pagination. No real programs or
account data are used. Physical Android print services still require device
acceptance.
