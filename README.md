# Ward Program Planner — native Flutter Android preview

A Flutter UI with local-device program and attendance storage, per-program optional attendance count, summary, editing, templates and agenda preview. No WebView, paid API, or individual attendance records. Colors and existing icon/logo are sourced from the authorized Ward Program Planner production web app.

This preview is **not** full web feature parity. Missing: exact original screen layout and typography (same colors and exact assets are reused; native layout is adapted), directory, invitations, hymn catalog, timer, prompter, script/handout sharing, native PDF/printing, and web data sync. Existing web records are not migrated.

Build: Flutter stable 3.47.9, Android SDK, JDK 17. Generate Android platform files in a temporary folder using `flutter create --no-pub --org com.angelocaringal --project-name ward_program_planner --platforms=android <temp-folder>`, copy its android/ directory to this project and run `python tool/configure_android.py` with librsvg2-bin installed, `flutter pub get`, `flutter analyze`, `flutter test`, `flutter build apk --release --split-per-abi`. The supplied GitHub Actions workflow produces optimized ABI-specific release-preview APKs and an unsigned-for-production test AAB when executed in a repository. Release AAB needs owner-approved package identity, Android signing and Google Play policy/account setup.

Each fresh launch shows a required independent/unofficial-app advisory. The credit, support email and exact GitHub repository link are shown in the app footer. External links open only when tapped; the GitHub repository is public. Acknowledgement is session-only; no permanent acceptance is recorded.

## v0.1.1 mobile visual and reliability revision

Native Flutter header follows the deployed web designer's navy bar, exact gold church icon, top menu, gold active underline, hero image and responsive colored template tiles. Lora and Source Sans 3 font files are losslessly converted from the deployed app's authorized web fonts; bundled SIL OFL license notices accompany the font files. Upcoming/Past/Archived tabs, date chips, preview/edit/conduct buttons, calendar filtering, archive/restore and duplicate actions reflect the existing web workflow. Duplicating a program intentionally leaves attendance unrecorded. Existing local records remain backwards-compatible.

Widget tests exercise the real Sacrament Meeting quick-start → editor → attendance and item dialog → save → program row interaction at 320, 360, 390 and 768 px and assert no Flutter exceptions. The item dialog owns and disposes its controllers only upon widget disposal; shared preferences is initialized lazily and storage errors remain visible without wiping records. These are test changes, not a verified diagnosis of the originally reported physical-device assertion; native device retest remains necessary.

CI produces optimized per-ABI release-preview APKs, and a release-mode preview bundle. All are development/test-signed using the generated Android scaffold, not Play production signing. Do not publish the preview AAB to Google Play. A clean install may be needed only if prior CI-generated test certificates differ; export or preserve old program data before removing an installed app.
