# mb01_file_recovery

## Overview

mb01_file_recovery is an Android application designed to help users recover deleted or lost files from their devices. The app provides a user-friendly interface for scanning device storage, previewing recoverable files, and restoring them efficiently. It supports various file types and offers features such as scan history, archive management, onboarding guidance, and settings customization.

### Key Features
- Deep scan for deleted or lost files
- Preview and selective recovery of files
- Scan history and archive management
- Guided onboarding and intuitive UI
- Settings for customizing recovery options

### Project Structure
- **app/src/main/java/com/meta/brain/file/recovery/**: Main application logic
  - **core/**: Core functionality and dependency injection
  - **data/**: Data models and repositories
  - **ui/**: User interface modules (home, results, scan loading, onboarding, etc.)
- **app/src/main/res/**: Resources (layouts, drawables, etc.)
- **build.gradle.kts**: Build configuration

## Build prerequisites

- JDK 17, Android SDK Platform 36, and the included Gradle 8.14.3 wrapper (Android 7.0/API 24 minimum).
- Authorized read access to the MetaBrain GitHub Maven package. Set `gpr.user` and `gpr.key` in your user Gradle properties, or set `GITHUB_USER` and `GITHUB_TOKEN` in the shell. Do not store them in this checkout.
- An authorized Firebase development project and its `app/google-services.json` containing the checked-in Android application ID. The file is not distributed here; do not commit it.

Run `python3 tools/check_setup.py` before Gradle. It checks the local Firebase file, application ID, and presence (not validity) of package credentials without printing values. Use `./gradlew :app:assembleDebug` from the checkout (Windows: `gradlew.bat :app:assembleDebug`). The preflight does not contact Firebase or the package registry; only a real authorized build can verify package access and APK assembly.

For device validation, use an authorized Android test device and synthetic files you intentionally create for the test. Verify supported types, cancel/restore, and output location; do not scan real customer storage. Android access permissions and available on-device data can limit what can be restored; this demo should not be relied on for guaranteed recovery.
