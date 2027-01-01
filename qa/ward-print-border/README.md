# Print border review

The live Gold ribbon / Living water styles deliberately use open sides or
very pale side strokes. Android PDF viewers can make the sides practically
invisible. The overlay adds a dark, inset, solid print frame with warm inner
accents. It does not change screen styles, content, saved records or the
selected style.

The source CSS `qa/ward-paper-design/paper-style.css` is byte-identical to the
live stylesheet (SHA-256 c16eae5fbd592b6b492febfa01cd50dacf00079a388b02b4796d08b60d9aab0b).

`python3 qa/ward-print-border/apply.py LIVE_STATIC_DIR NEW_STAGING_DIR`
copies a verified exact snapshot into a new directory and adds the stylesheet
to the HTML and offline cache. It refuses a different release. This is a
review-only overlay, not a production deployment. Rebase and revalidate if
the live release changes. No native APK is modified.

Verified with the actual live web app in Chromium, synthetic public programs,
and print-to-PDF with background printing off: A4 and Letter, eight frame
styles (0, 1, 6, 7, 8, 9, 10, 11), 70 rows, 4–5 pages. Every row survived and
both colored side strokes were detected on every page. Single-page
Fast & Testimony before/after PDFs were also visually inspected. Physical
Android printer and native Android APK output remain separate checks.
