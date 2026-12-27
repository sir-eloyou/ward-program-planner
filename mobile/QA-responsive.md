# Responsive repair candidate 0.2.1

This candidate is staged for QA only; do not release until acceptance. The published 0.2.0 remains available and user records are unchanged. Android package ID stays unchanged, versionCode 4.

## Confirmed BEFORE defects
- Exact release APK SHA-256 40fa6861d0bd95026a088245e3ae5cf414fbd4e45acac50d22d69074686258dc. Visual audit run 52076670185 captured 320, 360, 390 and 768dp, plus 360dp at 1.3 font scale. Fragmented inline counters, agenda summaries, metadata and inconsistent calendar/toolbar layout.
- Fault diagnostic run 52077551015 confirmed Print and Share PDF both rejected drawable location 'churchsymbol' as an unsupported filesystem scheme. The physical user's hymn-search crash did not reproduce on that emulator; broad searches still mounted every matching result and normalized titles repeatedly.
- User explicitly requested the APK link be omitted from the native app only; website release links remain intact.

## Candidate fixes and regression gates
- Native inline Text for adjacent raw fragments and emphasis, reflowing labels, compact counters, responsive header and calendar, 48dp touch targets, accessible selection and switch labels, original artwork/typography/branding unchanged. Officially independent advisory, support/attribution and repository remain.
- Original PNG is checksum-verified and embedded in a generated local JS module at build time so native PDF generation does not try to read Android drawable resource names with filesystem APIs. Test denies filesystem image reads, verifies exact embedded bytes and captures 14 direct-print/share HTML cases covering seven decorative styles, attendance empty/0/10.
- Preindex hymn titles once; defer search update, preserve original ranking and all 431 entries with explicit 20-results-per-page navigation. Compare 3,654 indexed and legacy rank cases, test search-clear-pagination-select and script counters at 320/360/390/768 and 1.3 font scale with native component tree mock.
- Preserve 384 built-in scripts and 66 template/language/style combinations. Existing extended state tests cover attendance, directory, archive/restore, copy, program design, custom script, reorder, and persistence.

## Required before release
Actual Android emulator responsive AFTER screenshots (all routes and font profiles), Print/PDF native chooser/save and share chooser, real generated PDF file extraction, hymn stress/typing/selection/clear/back with logcat and input timing. Verify all controls with a synthetic program on device wherever possible. Explicitly flag OS/external or inaccessible controls rather than claiming untested functionality. Physical phone acceptance and production signing remain separate.

## v0.2.2 polish based on actual v0.2.1 emulator screenshots and user feedback
Candidate 0.2.1 exact APK 9723ed5d460be210736d1b3b556496f5505c87d01f7625ce5eb83156e5339dc9 built successfully. Actual Android Save PDF worked, and Share PDF opened the native chooser. Pulled A4 PDF contains original logo and attendance 10. Native Print chooser opens, but direct save automation selected the wrong system control and needs a corrected test. Published/candidate signer identical; isolated old-to-new upgrade retained the seeded record and attendance, backup exported valid JSON; restore picker showed file but test then clicked a type filter. Corrected restore test needed.
The 0.2.1 screenshots showed additional genuine layout faults, including upper-biased button text/icons (user confirmed), merged semantic badges and totals, oversized tablet field grid/overlap, and teleprompter toolbar layout shifting as Scroll toggles to Pause. This polish explicitly centers shared button rows and labels, separates status/date/attendance/day counts, uses explicit paired tablet layout rows and compact program entry, stabilizes the toolbar, and adjusts landscape header and language controls. No modification of published app or website; user must review actual 0.2.2 screenshots before release.


## 0.2.3 additional mixed-language regression
- Per hymn, persist the explicitly selected catalogue edition independent of program script/print/share language. Existing items lacking preference retain auto-match-program behavior; user can reset to that setting.
- Same verified catalogue, no generated translations. The number and title remain a matching pair. If an edition is absent, display actual fallback edition and warning rather than fabricating a translation.
- Regression verifies all three hymn slots, all nine language pairings, legacy fallback, JSON round-trip, and native catalogue/preview/handout/copied share. Android emulator and actual PDF mixed-language capture still required.

## 0.2.4 owner-marked responsive refinement
- Native compact editor and preview actions use explicit balanced rows: Back compact, Share/Preview or Print equal halves, full-width Conduct at measured first-row height; no orphan button, consistent 8dp gaps.
- Calendar/Members actions fill equal available halves. Week title centered, equal previous/next arrow slots, centered date. Seven days are explicit equal card slots; 3+3+1 centered at phone/large text, seven across on wide tablet. All days remain pressable.
- Local exact mock-component suite passed all five profiles plus 3654 hymn ranking, 27 mixed-language cases and actual component preview/handout/copied share; actual emulator matched screenshots still pending. No Bikol bundled, no release. Existing v0.2.3 actual PDF/upgrade/hymn results remain separate exact-artifact evidence.

- Additional actual-device defect: long Add item picker extended below Android navigation bar and last options were unreachable. Explicit window-relative numeric height limits and flex-shrinking ScrollView keep modal interior within visible viewport. Local full component suite, all five profiles, now also verifies bounded picker and actual last Custom item save. Emulator last-option and Cancel verification required before release.

### Program list card (owner's annotated 390dp page 4)
- Date badge and title/status have distinct hierarchy; weekday/time icon pairs and recorded/unrecorded attendance have separate, readable positions. All four actions preserved. At 360dp and larger normal font, equal flexible Edit/Conduct slots and symmetric 48dp Share/Menu icon slots fill the row. At 320dp and larger text, a balanced two-by-two row layout uses visible icon labels.
- Component regression passed at 320, 360, 390, 768dp and 360dp 1.3 font scale, preserving all four action accessibility labels, row/slot proportions, title/status, independent attendance, previous toolbar/calendar/modal checks, 3654 search comparisons and 27 mixed hymn edition combinations. Exact Android screenshots and pixel/interaction checks are still required before release.
