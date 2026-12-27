# Android v0.2.7 approved UI review — not deployed

Basis: exact Bikol preview source d621ec203520f9036d28e52b3e3485e3d06c4433, full 390/768 actual Bikol proof in run 52140417662. The three selected user designs are implemented together, not a web or Flutter redesign.

- Header: existing navy/gold brand, one compact row with 48dp globe icon and hamburger. Current language remains in the accessible button name. The four language choices remain. No standalone Settings gear; the existing Settings route stays in the hamburger. Menu position remains measured below actual safe-area header.
- Program card A: larger date tile (month, day, weekday), serif title, clear status/clock; attendance separate with divider and icon; labeled Share/Edit/Conduct and icon-only accessible overflow. Narrow or large-text layout uses two action rows without losing controls. Stored dates, times and attendance are not mutated.
- Editor/Preview: same existing program record, two equal segmented tabs and compact Back + Conduct row; Share/Print only in Preview, original Script/Agenda/Handout, language and paper controls retained. Tab switching preserves draft fields and last selected preview format. Back/Conduct semantics unchanged; no automatic save/reopen changes.
- Existing timer/hourglass, local SQLite, secure sharing, private notes, PDF layouts, all four locales and official hymn catalog metadata are unchanged. Only common draft Bikol labels for new Preview headings added. No native speaker certification.
- Actual 320 (large font), 390 and 768 emulator test matrix runs on synthetic data in airplane mode. No external sends, storage writes or physical device installation. No release until Angelo reviews actual screenshots.
