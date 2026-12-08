# File Recovery for Android

An Android prototype for finding accessible recovery candidates, previewing them, and restoring selected files. The app includes onboarding, scan progress and results, plus scan-history and archive screens.

## Get started

1. Install JDK 17 and Android SDK Platform 36. The checked-in wrapper uses Gradle 8.14.3; the app requires Android API 24 or later.
2. Configure authorized access to the private Maven dependency. Use `gpr.user` and `gpr.key` in your user Gradle properties, or `GITHUB_USER` and `GITHUB_TOKEN` in the environment. Keep credentials outside the checkout.
3. Place the development Firebase configuration at `app/google-services.json`, with a client matching the app's application ID. Do not commit the file.
4. From the repository root, run:

   ```sh
   python3 tools/check_setup.py
   ./gradlew :app:assembleDebug
   ```

   On Windows, use `gradlew.bat` in place of `./gradlew`. The preflight checks local configuration without contacting the registry or Firebase. It does not validate credentials or build an APK.

## Try the recovery flow

On an authorized test device, use synthetic files and follow one scan through progress, results, preview, and selective restore. Verify what actually appears at the output location, how cancellation behaves, and whether the history/archive screens reflect the operation. Do not scan a device holding customer data.

## Code map and limits

- [App source](app/src/main/java/com/meta/brain/file/recovery) groups scan and restore screens under `ui`, data handling under `data`, and shared wiring under `core`.
- [Scan implementation notes](DEEP_SCAN_IMPROVEMENTS.md) and [restore implementation notes](RESTORE_FLOW_IMPLEMENTATION.md) describe the intended flows.

Android storage access and what remains available on the device determine what can be found and restored. A scan result is not a guarantee that deleted data can be recovered.
