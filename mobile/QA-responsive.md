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
