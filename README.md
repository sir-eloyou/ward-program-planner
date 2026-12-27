# Ward Program Planner — native Flutter Android preview

A Flutter UI with local-device program and attendance storage, per-program optional attendance count, summary, editing, templates and agenda preview. No WebView, paid API, or individual attendance records. Colors and existing icon/logo are sourced from the authorized Ward Program Planner production web app.

This preview is **not** full web feature parity. Missing: exact original screen layout and typography (same colors and exact assets are reused; native layout is adapted), calendar, directory, invitations, hymn catalog, timer, prompter, script/handout sharing, native PDF/printing, and web data sync. Existing web records are not migrated.

Build: Flutter stable 3.47.9, Android SDK, JDK 17. Generate Android platform files in a temporary folder using `flutter create --no-pub --org com.angelocaringal --project-name ward_program_planner --platforms=android <temp-folder>`, copy its android/ directory to this project and run `python tool/configure_android.py` with librsvg2-bin installed, `flutter pub get`, `flutter analyze`, `flutter test`, `flutter build apk --debug`. The supplied GitHub Actions workflow produces a debug APK and debug AAB for testing when executed in a repository. Release AAB needs owner-approved package identity, Android signing and Google Play policy/account setup.

Each fresh launch shows a required independent/unofficial-app advisory. The credit, support email and exact GitHub repository link are shown in the app footer. External links open only when tapped; the GitHub repository remains private. Acknowledgement is session-only; no permanent acceptance is recorded.
