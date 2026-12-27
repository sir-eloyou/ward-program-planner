# Ward Planner Android preview

The Android package com.angelocaringal.wardplanner.nativepreview uses native React Native views, Hermes, SQLite and separate storage. The generated planner logic comes from the public Ward Planner production snapshot (index-3JL4o8XR.js, SHA-256 5fbb8536e2c61ed2c960f4fb98a624bb1c079ad35985687fff85e37b0828b98b). A React element adapter maps the original controls to native primitives. Expo Print renders output documents only. There is no hosted app or WebView shell.

## Coverage and remaining acceptance

|Website paths and controls|Implementation and checks|Remaining device checks|
|---|---|---|
|Notice, brand, language, Dashboard, Programs, Templates, Settings, attribution, support and repository|Live mobile capture and React render traversal in native-smoke.cjs|External links, language switching and visual spacing|
|Quick start and all 11 program types|flow.cjs opens each type and enters Conduct and Teleprompter|Landscape and large fonts|
|Calendar by week, date, add, open, directory, member saving and archived assignment history|Original React logic, panel navigation in flow.cjs|Real keyboard, autocomplete and history|
|Upcoming, past, archived, edit, copy, restore, delete, save template, custom templates|Original filters and mutations, duplicate attendance reset|Confirmations, long lists and persistence|
|Program fields, roles, duration, incomplete flags, attendance summary and status|Synthetic saved records, blank vs zero vs 10 across share/print in flow.cjs|Keyboard and process death|
|17 agenda types, reorder, delete, hymn lookup, translations, draft invitation, notes, visibility and reviewed flags|Original field logic and 431 hymn catalog entries|Hymn search, item operations and external sends|
|Reflective and Brief, English, Tagalog and Cebuano, combined introductions, cues, custom script and reset|web-scripts.cjs compares 384 default sections to website output. verify.cjs exercises 66 custom-script combinations|Personalized speaker, language and hymn combinations|
|Conduct, timer, reset, font size, night mode, full screen, section stepping and scroll speed|Original timing, native scrolling and wake lock. Flow tests enter and leave prompter|On-device readability, timing and battery behavior|
|Preview, Script, Agenda, Handout, Letter, A4, half sheet, Print/PDF|Native print output, attendance and matching per-program decoration settings|Physical printer and multipage margins|
|Share handout and conductor script, language, warning, copy/share link or text, PDF, QR|Original public-field filter, encrypted snapshot endpoint with offline fallback. Tests check note exclusion and counts|System share targets, QR scan, online encrypted upload and PDF saving|
|Incoming read-only shared links|The existing website opens these links in the browser|No native incoming link handler|
|Settings, default ward, separate UI/script/handout languages, JSON backup and restore|Website-compatible schema and Android file picker|Real file-provider restore. Existing Flutter records stay in Flutter|

For a manual website transfer, keep a private website JSON backup. Restoring replaces records in the receiving app after confirmation. Save a separate backup of the destination first. No automatic sync or Flutter database access is provided. Keep the old installation and verified backups. Preview APKs use a test certificate.

See .github/workflows/native-preview.yml for reproducible font and artwork recovery, native scaffolding and build steps. Do not submit the AAB to Google Play. Website screenshot references and logs are from synthetic sessions.

The emulator screenshot proved Android rendered the variable Source Sans face at an excessively light weight. Native builds now derive static 400/600/700 faces from the exact original authorized Source Sans font. A bounded screen-transition assertion retries a still-visible navigation action once after native modal dismissal; actual Android navigation must pass, and infrastructure failures are not hidden. The Print/Share test captures fourteen exact production HTML payloads across seven per-program designs and attendance blank/0/10; Chromium output is separately verified by PDF text extraction, but physical Android system print still needs device acceptance.
