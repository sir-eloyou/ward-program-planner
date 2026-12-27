# Ward Program Planner

An independent, unofficial ward and branch program planner with the original responsive web interface and a **native React Native Android app** in development.

- **Website:** [Ward Program Planner](https://ward-program-planner.vercel.app/)
- **Android:** React Native + Hermes + SQLite, native controls (not a WebView wrapper). The [React Native preview branch](https://github.com/sir-eloyou/ward-program-planner/tree/react-native-preview) is being verified before its downloadable APK release.
- **Releases:** [Android test previews](https://github.com/sir-eloyou/ward-program-planner/releases). Earlier Flutter previews remain available as a legacy fallback until the React Native app passes physical-device acceptance.

## Features

Programs, templates, calendar, agenda and directory; optional attendance counts and history; program scripts and hymn lookup; conduct timer and teleprompter; customizable print/PDF handouts, decorative symbols and borders; sharing and backups. The native app aims to match the existing website's design, logo, typography, and workflows. The website and app use local storage; there is no automatic data sync.

## Android development

The `react-native-preview` branch contains the React Native source under `mobile/`. See its [device and feature parity checklist](https://github.com/sir-eloyou/ward-program-planner/blob/react-native-preview/mobile/PARITY.md) and [Android GitHub Actions workflow](https://github.com/sir-eloyou/ward-program-planner/blob/react-native-preview/.github/workflows/native-preview.yml) for the reproducible build and verification process.

Preview APKs are test-signed and are not a Google Play production release. Preserve existing installations and back up your programs before changing versions. Do not uninstall an existing app if prompted by a signing or package conflict. Physical-device and full visual parity acceptance are still pending. Legacy Flutter source will be removed from the active codebase only after React Native acceptance; Git history and previous releases will remain available.

## About

This is not an official app of The Church of Jesus Christ of Latter-day Saints.

Vibecoded by Angelo Caringal. For issues, problems, or suggestions, email [angelobcaringal@gmail.com](mailto:angelobcaringal@gmail.com) or use [GitHub Issues](https://github.com/sir-eloyou/ward-program-planner/issues).
