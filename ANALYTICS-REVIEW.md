# Ward Planner optional analytics — review only
Android base: `94b9a520b3d19270a007642ecc80717471535b81` — published tag `v0.2.9-rn-preview.1`.
Local branch: `review/privacy-first-analytics` (not pushed, no APK released).

## Account configuration
Separate GA4 property **Ward Planner**: property 571796685 in account 337989511.
Dashboard: https://analytics.google.com/analytics/web/#/a337989511p571796685/reports/intelligenthome
Web: stream 16639635093, measurement ID G-JT6MK8GKX9; enhanced measurement disabled.
Android: stream 16639964289, package com.angelocaringal.wardplanner.nativepreview, Firebase app ID 1:738752397178:android:66d8757070fac25f24e0c3. New Firebase project provisioned automatically by GA, no existing Firebase project selected. No billing enabled or new terms accepted by agent. Both streams showed no data received; live verification deliberately skipped.
Property: Google Signals and user-provided/hashed data remained OFF, granular device/location OFF, ads personalization prohibited in all 307 regions, event and user data retention minimum 2 months and reset-on-new-activity OFF. No account-wide settings changed.

## What the Android review implements
- Default OFF. Footer control: Allow optional statistics / Turn off / Testing mode (owner can exclude their own use on each device). No functionality depends on consent.
- Separate native preferences store only off/on/test. No program data in telemetry. Session startup honors only the previously explicit opt-in. No analytics bridge or Firebase config in ordinary build.
- Optional build gate `WARD_ENABLE_ANALYTICS_BUILD=1` requires path `WARD_GOOGLE_SERVICES_JSON` and verifies exact package and Firebase app ID. The actual project config is intentionally not committed or included. Config download wasn't confirmed; no live provider build/tests.
- Manifest removes FirebaseInitProvider and AD_ID permission; analytics collection and automatic screen reporting disabled by default, all consent denied, ad personalization signals off. Native bridge manually initializes only on valid opt-in, disables collection on withdrawal/test mode, and resets local analytics data if initialized. Analytics bridge accepts exact visit/route/action enums and cannot accept a program object or raw label through intentional APIs. No user ID, account, name, attendance, title, church affiliation, worship/hymn details, URL, query, fragment, shared link, text or record ID is passed; no ad SDK, no auth, no crash reporter or FCM integration.
- Custom event vocabulary: app_visit (no parameters); planner_screen (screen=dashboard/program_list/templates/settings/editor/preview/workspace); planner_action (action=create/duplicate/open/share/export). No raw labels or IDs. The SDK still internally generates pseudonymous IDs and may process automatic technical events; this is not a promise of perfect anonymity.

## What must be done before activation/release
1. Obtain the exact stream's private deployment config in Firebase console; save outside Git and confirm package+app ID. Confirm Google's current privacy/usage terms allow this app's narrowly generic analytics; owner must personally accept any new legal agreement.
2. Owner reviews and approves separate analytics build/testing. Run Expo prebuild with the optional flag and private config, validate merged manifest and SDK versions. Compile/install on isolated emulator/test device with telemetry blocked; inspect startup traffic before consent, explicit opt-in mock/controlled capture, opt-out, testing mode, no Ad ID, no auto screen, reboot, and no sensitive fields. Cold start and real Firebase SDK transmission have not been verified. Do not ship until this passes and owner approves actual collection.
3. Consent notices must be clear and localized, separate from mandatory advisory; update privacy policy to disclose Google, provider-generated pseudonymous IDs and technical metadata, intended usage, retention, choice/withdrawal, no ads. Real-user analytics must remain off until this is approved.
4. Configure reports for aggregate users, visits, and generic feature counts only. Never create user-ID, audience, attribution/ads integration, demographic profiling or raw data export. Inspect/report aggregate only.

## Limits and reporting
Active users are estimates of consenting devices/browsers, not a count of identified people; users with consent off, test mode, blocked traffic or no internet are undercounted. User activity cannot be recognized individually; to exclude Angelo's visits, choose Off or Testing mode on each device/browser before use. No retrospective identity matching. Report weekly trends only after verified data is present; until then dashboard zero means no collection, not necessarily no visitors. GA reporting can take time and retention controls do not remove all aggregate reports. If absolute absence of provider-generated identifiers is required, use an alternative first-party count-only collector with no lasting pseudonymous identifiers and accept no unique-user metrics. That alternative is not integrated here.

## Tests
Eight Node tests passed (synthetic bridge, whitelist, default/test/off, no init, prior opt-in restore, missing provider, exact manifest transform). Actual React Native source parsed with Babel. No native Kotlin compilation, installed APK, actual merged-manifest output, or real provider network tested. No live events sent.

Official references:
- https://firebase.google.com/docs/analytics/android/configure-data-collection
- https://firebase.google.com/docs/analytics/screenviews
- https://developers.google.com/tag-platform/security/guides/app-consent?consentmode=basic&platform=android
- https://firebase.google.com/docs/android/setup
- https://firebase.google.com/docs/reference/android/com/google/firebase/analytics/FirebaseAnalytics
