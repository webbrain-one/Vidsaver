# Vidsaver

Vidsaver is a Flet-based video downloader for saving videos from supported social/video platforms to the device. It uses `yt-dlp` for download handling and provides a simple mobile/desktop UI for pasting a link, downloading, viewing saved videos, and deleting downloads.

**Download TikTok and Instagram reels without watermark in Full HD**

## Features

- Download videos from common video URLs supported by `yt-dlp`.
- Android downloads are published through MediaStore to:
  ```text
  Movies/Vidsaver
  ```
- Android videos appear in Gallery without broad storage access or a media scan.
- Downloads list with video metadata, file size, platform chip, play action, delete confirmation, and platform filters.
- Built-in video playback with `flet-video`.
- Light/dark/system themes with bundled Space Grotesk + Inter typography.
- Settings persistence (theme mode, auto-paste) in the app data directory.
- Android APK release builds target `arm64-v8a`.
- GitHub Releases attach:
  ```text
  Vidsaver-vX.Y.Z-Windows.zip           (portable, extract and run)
  Vidsaver-vX.Y.Z-Windows.msi           (Windows Installer package)
  Vidsaver-vX.Y.Z-Android-arm64-v8a.apk (raw APK, direct sideload)
  Vidsaver-vX.Y.Z-Android-arm64-v8a.zip (compressed APK, extract then install)
  ```
### Mobile Demo

![Demo](/src/assets/demo.jpg)

### Windows Demo

![Demo](/src/assets/demo1.png)
![Demo](/src/assets/demo2.png)
![Demo](/src/assets/demo3.png)

## Tech Stack

- Python 3.12+
- Flet 0.86.x
- flet-video
- [flet-media-scanner](https://pypi.org/project/flet-media-scanner/) 1.7+ (published PyPI extension)
- yt-dlp
- uv

## Architecture

Vidsaver 2.x is a layered app under `src/vidsaver/`:

```text
src/
|-- main.py                  # minimal entry point
`-- vidsaver/
    |-- app/                 # AppContext composition root, shell, router
    |-- config/              # constants + persisted settings
    |-- core/                # typed events, thread-safe EventBus, error taxonomy
    |-- models/              # frozen dataclasses (platform, download task, media item)
    |-- repositories/        # metadata JSON store + MediaStore inventory merge
    |-- services/            # yt-dlp orchestration, MediaStore, clipboard, paths
    `-- ui/                  # design system, components, views (Home/Downloads/Player/Settings)
```

Key ideas:

- **EventBus** decouples the download worker thread from the UI loop; every subscriber handler runs on the UI loop via `call_soon_threadsafe`.
- **Repositories** own persistence. Metadata stays a flat `{display_name: record}` JSON mapping with a reserved `_schema` marker so v1 libraries migrate losslessly.
- **MediaStore wins**: on Android, saved records are reconciled against the MediaStore inventory on every library load, pruning deleted items while keeping enrichment fields (platform, URL, date).
- The only module that talks to `flet-media-scanner` is `services/media_store_service.py`; desktop platforms get a no-op implementation.

## Project Structure

```text
.
|-- .github/workflows/
|   |-- all-builds.yml
|   `-- generate-android-keystore.yml
|-- assets/
|   `-- fonts/                # Space Grotesk + Inter (OFL licensed)
|-- src/
|   |-- assets/
|   |   |-- icon.png
|   |   `-- splash_android.png
|   |-- cookies.txt
|   |-- main.py
|   `-- vidsaver/
|-- tests/
|-- pyproject.toml
`-- README.md
```

## Run Locally

Install dependencies and run the app:

```bash
uv run flet run
```

Run as a web app:

```bash
uv run flet run --web
```

## Tests And Lint

```bash
uv run pytest -q        # unit tests (repositories, event bus, models, settings, errors)
uv run ruff check src tests
uv run ruff format src tests
```

Android-only code paths (MediaStore publishing, permission gating) are covered by pure-Python tests around them; device behavior should be smoke-tested on a real phone before releases.

## Android Permissions

On Android 13+, Vidsaver requests media permissions at startup via `flet-media-scanner` (`check_permissions` / `request_permissions`). Downloads go into app-private staging storage, then publish through Android MediaStore.

```toml
"android.permission.INTERNET" = true
```

## Build Locally

Android arm64 APK:

```bash
uv run flet build apk --split-per-abi --arch arm64-v8a --yes --verbose
```

Windows:

```bash
uv run flet build windows --yes --verbose
```

## GitHub Release Workflow

The main release workflow is:

```text
.github/workflows/all-builds.yml
```

It runs only when a version tag is pushed:

```bash
git tag v2.0.0
git push origin v2.0.0
```

To delete a tag locally and remotely (if you need to recreate/re-tag):

```bash
git tag -d v2.0.0
git push origin :refs/tags/v2.0.0
```

Normal pushes to `main` do not run the heavy release build.

The workflow builds:

- Windows
- Android APK, `arm64-v8a` only

The release job refuses to publish an Android APK unless the APK filename contains:

```text
arm64-v8a
```

This prevents accidentally uploading a mislabeled `armeabi-v7a` APK.

## Android Signing

Stable Android signing is required if users should install new APK versions over old ones without uninstalling.

The release workflow expects these GitHub Actions secrets:

```text
ANDROID_KEYSTORE_BASE64
ANDROID_KEYSTORE_PASSWORD
ANDROID_KEY_PASSWORD
ANDROID_KEY_ALIAS
```

If these secrets are missing, Android release builds fail intentionally instead of publishing a debug-signed APK.

## Generate Android Keystore In GitHub

If you do not have Java, Android Studio, or Android tooling locally, use the manual workflow:

```text
.github/workflows/generate-android-keystore.yml
```

Steps:

1. Open GitHub Actions.
2. Run `Generate Android Keystore Secret`.
3. Keep the default alias as `vidsaver`, or enter another alias.
4. Download the `android-keystore-github-secrets` artifact.
5. Copy each value from `android-keystore-github-secrets.txt` into GitHub repository secrets:
   ```text
   ANDROID_KEYSTORE_BASE64
   ANDROID_KEYSTORE_PASSWORD
   ANDROID_KEY_PASSWORD
   ANDROID_KEY_ALIAS
   ```
6. Delete the artifact after copying the values. The workflow sets artifact retention to 1 day.

After this one-time setup, future release APKs are signed automatically with the same key.

## Install And Update Notes

- **Windows (MSI Installer)**: Download `Windows.msi` → double-click to install. Creates Start Menu shortcuts and supports standard Windows installation/uninstallation.
- **Windows (Portable)**: Download `Windows.zip` → extract anywhere and run `vidsaver.exe`.
- **Android**: Download `Android-arm64-v8a.apk` for direct sideload, or `Android-arm64-v8a.zip` (extract then install the `.apk` inside).
- If an older version was installed from a wrong ABI, split APK, or different signing key, Android may show an install/package mismatch error.
- In that case, uninstall the old app once, then install the new signed APK.
- After stable signing is configured, future APKs should install over previous versions normally.

## Download Behavior

When a link is submitted:

1. The app shows an active progress bar immediately.
2. `yt-dlp` analyzes the URL.
3. When download progress is available, the progress bar shows percentage.
4. On Android, the finished file is published to MediaStore under `Movies/Vidsaver`.

Fast downloads may finish before much percentage progress is visible.

## Cookies

`src/cookies.txt` is used by `yt-dlp` for sites that require cookies. Keep it updated if a platform starts blocking downloads or requires login/session data.

## Troubleshooting

### `ModuleNotFoundError: certifi`

Make sure the APK was built after `certifi`, `charset-normalizer`, `idna`, and `urllib3` were added to `pyproject.toml`.

### APK Installs As 32-bit

Use one of the Android release assets:

```text
Vidsaver-vX.Y.Z-Android-arm64-v8a.apk   ← direct sideload
Vidsaver-vX.Y.Z-Android-arm64-v8a.zip   ← extract then install the .apk inside
```

The workflow now fails if it cannot find an actual `arm64-v8a` APK.

### New Version Will Not Install Over Old Version

This is usually caused by a different signing key or a previous wrong ABI/split install. Configure stable signing secrets and uninstall the older build once if necessary.

### Video Does Not Appear In Gallery

The app saves through MediaStore to `Movies/Vidsaver`. Some Gallery apps may still take a short time to refresh their cache.

## Useful Links

- [Flet documentation](https://flet.dev/docs/)
- [Flet Android packaging](https://flet.dev/docs/publish/android/)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [flet-media-scanner on PyPI](https://pypi.org/project/flet-media-scanner/)
