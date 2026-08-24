# Vidsaver 2.x — Master Codex Engineering Prompt

## 0. Workspace and Scope

The repository currently open in this Codex workspace is my **local clone** of:

`https://github.com/fazi-gondal/Vidsaver`

This local Vidsaver repository is the **only repository you are allowed to modify**.

Use these repositories as read-only references:

### Architecture + UI reference

`https://github.com/fazi-gondal/Video-Downloader`

Use it for:

* application architecture
* service separation
* AppContext/AppShell patterns
* event-driven architecture
* views/components organization
* theme/design system
* responsive navigation
* loading/error/empty states
* reusable UI components
* code organization

### Latest MediaStore extension reference

`https://github.com/fazi-gondal/flet-media-scanner`

Use it for:

* current MediaStore API
* Android implementation
* Flet extension registration
* permissions
* media querying
* albums
* thumbnails
* rename/move/delete
* native Kotlin integration
* current packaging requirements

**Do not modify either reference repository.**

---

# 1. Mission

Modernize the local Vidsaver project into a clean, production-grade **Vidsaver 2.x** architecture.

The target is:

```text
Current Vidsaver
      +
Video-Downloader architecture
      +
Video-Downloader design principles
      +
latest flet-media-scanner
      +
mobile-first Vidsaver UX
      =
Vidsaver 2.x
```

Do **not** clone `Video-Downloader`.

Do **not** rewrite Vidsaver from scratch without first understanding and preserving existing behavior.

Move working functionality into a stronger architecture, then improve the implementation where appropriate.

---

# 2. First Task: Inspect Before Editing

Before changing any file, completely inspect the local workspace.

Run:

```bash
git status
git branch --show-current
git log --oneline -15
```

Then inspect:

```text
project tree
pyproject.toml
README.md
src/
tests/
assets/
.github/
agent/Codex instructions
Flet configuration
Android configuration
existing package configuration
```

Identify:

* application entry point
* current app architecture
* current views
* current navigation
* current download implementation
* yt-dlp integration
* MediaStore integration
* metadata storage
* storage paths
* player implementation
* build system
* Android configuration
* desktop configuration
* CI/CD
* tests
* existing local extensions
* existing skills/instructions

Do not start implementation until you understand the current architecture.

---

# 3. Inspect Reference Repositories

Inspect the actual current implementation of:

```text
fazi-gondal/Video-Downloader
fazi-gondal/flet-media-scanner
```

Do not depend on old assumptions.

For `Video-Downloader`, inspect especially:

```text
video_downloader/ui/app.py
video_downloader/ui/theme.py
video_downloader/ui/views/
video_downloader/ui/components/
video_downloader/services/
video_downloader/models/
video_downloader/core/
```

Study the architecture and design patterns.

For `flet-media-scanner`, inspect:

```text
README.md
pyproject.toml
Python API
Flutter bridge
Android Kotlin implementation
current release/version
```

Use the repository's actual current API as the source of truth.

---

# 4. Current-Version Verification

Because this project depends on external repositories and packages that may change:

Before implementation, verify the currently available:

* Flet version used by Vidsaver
* `flet-video` version
* `flet-media-scanner` version
* current scanner API
* current Flet extension registration requirements

Do not blindly assume that a previous version or API is still current.

Maintain compatibility with the existing Vidsaver version unless upgrading is justified and verified.

---

# 5. Architectural Target

Refactor toward:

```text
Vidsaver/
├── src/
│   ├── main.py
│   │
│   └── vidsaver/
│       ├── app/
│       │   ├── shell.py
│       │   ├── context.py
│       │   ├── router.py
│       │   └── state.py
│       │
│       ├── config/
│       │   ├── constants.py
│       │   └── settings.py
│       │
│       ├── core/
│       │   ├── errors.py
│       │   ├── events.py
│       │   └── event_bus.py
│       │
│       ├── models/
│       │   ├── download.py
│       │   ├── media.py
│       │   ├── platform.py
│       │   └── library.py
│       │
│       ├── services/
│       │   ├── download_service.py
│       │   ├── media_store_service.py
│       │   ├── metadata_service.py
│       │   ├── clipboard_service.py
│       │   └── platform_service.py
│       │
│       ├── repositories/
│       │   ├── metadata_repository.py
│       │   └── media_repository.py
│       │
│       └── ui/
│           ├── theme.py
│           ├── navigation.py
│           │
│           ├── components/
│           │   ├── app_bar.py
│           │   ├── url_input.py
│           │   ├── download_button.py
│           │   ├── download_card.py
│           │   ├── progress_card.py
│           │   ├── media_card.py
│           │   ├── media_grid.py
│           │   ├── filter_chips.py
│           │   ├── platform_chip.py
│           │   ├── status_pill.py
│           │   ├── empty_state.py
│           │   ├── error_state.py
│           │   ├── section_header.py
│           │   └── toast.py
│           │
│           └── views/
│               ├── home_view.py
│               ├── downloads_view.py
│               ├── player_view.py
│               ├── settings_view.py
│               └── about_view.py
│
├── assets/
├── tests/
├── pyproject.toml
└── README.md
```

This is a target, not an absolute requirement.

Change the structure if inspection demonstrates a cleaner solution.

Avoid unnecessary abstraction.

---

# 6. Architecture Rules

Use these boundaries:

```text
UI
 ↓
Application state/context
 ↓
Services
 ↓
Repositories/native integrations
```

### UI

Responsible for:

* rendering
* user interaction
* presentation state

Must not contain:

* yt-dlp orchestration
* filesystem business logic
* native MediaStore implementation
* metadata persistence logic

### Services

Responsible for:

* business operations
* download execution
* MediaStore integration
* clipboard abstraction
* platform behavior

### Repositories

Responsible for:

* persistence
* metadata retrieval
* storage abstraction

### Models

Responsible for typed domain data.

### Core

Responsible for:

* events
* errors
* shared infrastructure

---

# 7. `main.py`

Make `src/main.py` minimal.

Target:

```python
import flet as ft

from vidsaver.app.shell import AppShell


async def main(page: ft.Page):
    shell = AppShell(page)
    await shell.start()


ft.run(main)
```

Do not put major business or UI logic inside `main.py`.

---

# 8. AppContext

Create a central application context inspired by `Video-Downloader`.

It should own shared application services/state.

Conceptually:

```python
class AppContext:
    page
    settings
    event_bus
    download_service
    media_store
    metadata
    clipboard
    platform
    current_download
    current_media
```

Use lazy initialization where it makes sense.

Avoid global mutable state.

Do not create circular dependencies between UI and services.

---

# 9. Application Router

Do not continue using a large root function with deeply nested conditions such as:

```python
if playing_file:
    ...
elif active_tab == 0:
    ...
```

Create a small route/state abstraction.

Target routes:

```text
HOME
DOWNLOADS
PLAYER
SETTINGS
ABOUT
```

The router should support:

```text
navigate
back
replace
current route
route-specific data
```

Do not introduce a complex routing framework just for this.

---

# 10. Event System

Implement a lightweight event system inspired by `Video-Downloader`.

Minimum events:

```text
DownloadQueued
DownloadStarted
DownloadProgress
DownloadPublishing
DownloadCompleted
DownloadFailed

MediaSaved
MediaDeleted
MediaChanged

LibraryChanged

NavigationChanged
```

Long-running operations must publish events/state rather than directly manipulating UI controls.

---

# 11. Download Service

Move all yt-dlp/download orchestration into:

```text
services/download_service.py
```

It must handle:

```text
URL validation
platform detection
yt-dlp execution
progress
status
temporary file management
completion
errors
MediaStore publishing
metadata recording
cleanup
```

Do not block the Flet UI loop.

Use asynchronous/non-blocking execution correctly.

Preserve all existing download features.

---

# 12. Download Model

Introduce a typed download model instead of passing arbitrary dictionaries throughout the app.

Example:

```python
@dataclass
class DownloadTask:
    id: str
    url: str
    title: str = ""
    platform: str = ""
    status: str = "queued"

    progress: float = 0.0
    speed: str = ""
    eta: str = ""

    file_name: str = ""
    file_size: int = 0

    source_path: str = ""
    content_uri: str = ""

    error: str = ""
```

Adapt fields to the real Vidsaver requirements.

---

# 13. MediaStore Service

Create:

```text
services/media_store_service.py
```

This is the only layer that should know about `flet-media-scanner`.

The UI must never directly invoke scanner methods.

Use the actual current scanner API discovered during inspection.

The service should expose a Vidsaver-friendly API such as:

```python
initialize()
check_permissions()
request_permissions()

save_video()
list_videos()
get_assets()
get_albums()

delete_media()
delete_assets()

rename_asset()
move_asset()

get_thumbnail()
```

Only expose methods Vidsaver actually needs.

---

# 14. Do Not Duplicate flet-media-scanner

Remove obsolete duplicated/local scanner implementation where appropriate.

Do not maintain a forked scanner inside Vidsaver when the published package provides the required functionality.

Production Vidsaver should prefer the published scanner dependency.

Only retain a local development copy when there is a concrete reason and the dependency workflow explicitly requires it.

Do not silently keep old scanner code alongside the new scanner.

---

# 15. Android MediaStore Is the Source of Truth

For Android:

```text
MediaStore
    =
authoritative media inventory
```

Metadata storage is enrichment.

MediaStore provides:

```text
content_uri
display_name
mime_type
relative_path
size
date_added
date_modified
width
height
duration
```

Vidsaver metadata can provide:

```text
original URL
platform
source title
download-specific metadata
```

The library must be able to recover even when:

* app metadata is missing
* app restarts
* app updates
* user removes files externally
* file names change
* MediaStore changes

---

# 16. Android Download Pipeline

Target:

```text
User enters URL
      ↓
DownloadService
      ↓
yt-dlp
      ↓
application cache/temp directory
      ↓
MediaStoreService.save_video()
      ↓
Movies/Vidsaver/
      ↓
content_uri
      ↓
metadata persistence
      ↓
delete temporary source file
      ↓
LibraryChanged
```

Do not unnecessarily write downloads to broad public filesystem paths before publishing to MediaStore.

Use correct Flet storage APIs.

---

# 17. Permissions

Do not request every media permission immediately on application startup.

Use:

```text
check_permissions()
```

and request only when a feature requires access.

Handle:

```text
granted
denied
denied_forever
unknown
```

Give users a meaningful explanation when permission is required.

Do not hard-code platform behavior without verifying the current scanner implementation.

---

# 18. MediaStore Change Observer

Use the current scanner's change notification mechanism when useful.

Target:

```text
MediaStore change
      ↓
filter/debounce
      ↓
LibraryChanged
      ↓
refresh library
```

Do not trigger expensive full-library refreshes for every native event.

---

# 19. Library Architecture

Refactor the current library into:

```text
MediaStoreService
      ↓
MediaRepository
      ↓
DownloadsView
      ↓
MediaCard
```

The current metadata-driven library should be migrated toward MediaStore-backed data.

Metadata should enrich the MediaStore records rather than define which videos exist.

---

# 20. Metadata Migration

Do not destroy existing `metadata.json` content.

If schema changes:

1. detect old schema;
2. migrate it;
3. preserve information;
4. normalize records;
5. write the new format safely.

Existing user downloads must remain discoverable.

---

# 21. UI Design System

Use `Video-Downloader` as the UI/design reference.

Preserve Vidsaver's own identity.

Build centralized design tokens:

```text
Typography
Spacing
Radius
Colors
Surfaces
Buttons
Inputs
Cards
Status styles
```

Recommended starting point:

```text
Headline:
Space Grotesk

Body:
Inter

Card radius:
16

Control radius:
10

Pill:
999
```

Use theme-aware colors.

Do not scatter hard-coded colors throughout views.

---

# 22. Theme

Support:

```text
Light
Dark
System
```

Create:

```text
ui/theme.py
```

The theme should define:

```text
palette
typography
surfaces
spacing
radii
button styles
input styles
card styles
```

Follow the tonal surface approach seen in `Video-Downloader`.

Do not depend on shadows for every hierarchy level.

---

# 23. Home Screen

Redesign Home into a proper dashboard.

Target information hierarchy:

```text
App header
      ↓
Hero title/subtitle
      ↓
URL input
      ↓
Download CTA
      ↓
Supported platforms
      ↓
Active download/progress
      ↓
Recent downloads
```

The Home screen must remain fast and uncluttered.

Mobile gets priority.

Desktop should use wider spacing and a larger content area.

---

# 24. URL Input Component

Create:

```text
ui/components/url_input.py
```

It should support:

```text
paste
clipboard detection
URL validation
submit
focus
platform recognition
disabled/loading states
```

Do not duplicate clipboard logic in HomeView and elsewhere.

---

# 25. Clipboard Behavior

Preserve the current Vidsaver clipboard functionality.

Support:

* manual paste
* optional automatic detection
* lifecycle/resume behavior where appropriate
* invalid clipboard content handling

Do not repeatedly overwrite user-entered text.

Do not run aggressive clipboard polling.

---

# 26. Supported Platforms

Create centralized platform definitions.

Do not scatter domain strings throughout application code.

Use a model/configuration such as:

```python
@dataclass(frozen=True)
class Platform:
    name: str
    domains: tuple[str, ...]
    icon: ...
```

Use the real list supported by the current Vidsaver implementation.

Do not remove existing supported platforms.

---

# 27. Download Progress UI

Create reusable:

```text
DownloadProgressCard
```

Display useful state such as:

```text
title
platform
progress
speed
ETA
status
```

Use states:

```text
Queued
Fetching
Downloading
Publishing
Completed
Failed
```

Provide visual feedback without causing layout instability.

---

# 28. Downloads Screen

Create a dedicated:

```text
DownloadsView
```

Include:

```text
header
filter chips
sort
media list/grid
empty state
```

Mobile:

```text
one-column list
```

Desktop/tablet:

```text
responsive grid or wider list
```

Each media item should provide:

```text
thumbnail
title
platform
size
date
play
delete
context actions
```

---

# 29. Media Cards

Create reusable:

```text
MediaCard
```

Avoid duplicated card implementation between Home and Downloads.

Support appropriate variants:

```text
compact
standard
featured/recent
```

Only implement variants that have real usage.

---

# 30. Thumbnail Handling

Use scanner/native thumbnails where appropriate.

Do not make hundreds of native thumbnail requests during every render.

Use caching where practical.

Never block initial UI rendering because a thumbnail is unavailable.

Fallback to an icon/placeholder.

---

# 31. Player

Preserve the current Flet video player capability.

Move it to:

```text
ui/views/player_view.py
```

The player should operate from the media model.

Prefer:

```text
content_uri
```

for Android MediaStore playback where supported by the current player.

Provide local-path fallback where required.

Support:

```text
play
pause
seek
back
```

---

# 32. Navigation

Mobile:

```text
Home
Downloads
Settings
```

using an appropriate Flet navigation control.

Desktop:

```text
Sidebar / NavigationRail
```

using the architectural principles from `Video-Downloader`.

The player should use a focused presentation without unnecessary navigation chrome.

---

# 33. Responsive Design

Validate layouts for:

```text
Android phone portrait
Android phone landscape
small desktop window
large desktop window
```

Do not rely on fixed sizes that only work at one resolution.

Use adaptive Flet layouts.

Keep important controls reachable on small screens.

---

# 34. Settings

Create a dedicated SettingsView.

Only add meaningful settings.

Potential areas:

```text
Theme
Auto-paste
Notifications
Download behavior
About
```

Persist settings through the configuration/repository layer.

Do not store settings in UI controls or global variables.

---

# 35. Error Architecture

Create meaningful application errors.

Minimum categories:

```text
InvalidUrlError
UnsupportedPlatformError
NetworkError
DownloadError
MediaStoreError
PermissionError
StorageError
MetadataError
```

Map internal exceptions into user-facing messages.

Log technical information separately.

Do not display raw tracebacks to end users.

---

# 36. Loading / Empty / Error States

Create reusable UI components:

```text
Skeleton
EmptyState
ErrorState
ProgressState
StatusPill
Toast
```

Examples:

```text
No downloads yet
Download your first video and it will appear here.
```

Keep states visually consistent with the overall design system.

---

# 37. Preserve Existing Functionality

Create a feature inventory before refactoring.

At minimum verify preservation of:

```text
video downloading
supported platforms
progress
metadata
downloads library
playback
delete
Android Gallery publishing
desktop support
Android packaging
CI/CD
```

Do not remove a feature merely because it is implemented in an inconvenient file.

Move it first, then improve it.

---

# 38. Dependency Management

Inspect the existing `pyproject.toml`.

Do not upgrade every package indiscriminately.

Maintain verified compatibility between:

```text
Flet
flet-video
yt-dlp
flet-media-scanner
Python
```

Use the latest compatible scanner release verified during implementation.

Avoid unnecessary new dependencies.

Prefer standard library/Flet/current dependencies whenever practical.

---

# 39. Flet Extension Configuration

Verify:

```toml
[tool.flet.extensions]
flet_media_scanner = "flet_media_scanner.Extension"
```

and any other required current configuration.

Verify that the scanner package is actually bundled into Android builds.

Do not assume that a working Python import automatically means the Android extension is packaged correctly.

---

# 40. CI/CD

Inspect the existing Vidsaver workflows before changing them.

Preserve working release behavior.

Update only where required by the architecture/dependency changes.

Validate:

```text
Android build
Windows build
other existing targets
release artifact generation
```

Do not rewrite CI merely for stylistic reasons.

---

# 41. Tests

Add/update tests for:

```text
URL validation
platform detection
download state transitions
metadata migration
MediaStore result conversion
library merging
settings persistence
error mapping
```

Mock native MediaStore interactions for unit tests.

Do not require Android hardware for ordinary unit tests.

Separate integration/device tests from unit tests.

---

# 42. Code Quality

Follow the repository's existing formatting/lint/type-checking tools.

Run the configured tools after meaningful changes.

Avoid:

```text
unused imports
dead code
duplicate helpers
type ignores without reason
broad exception swallowing
UI/business-logic mixing
circular imports
```

Keep functions focused.

Prefer explicit types.

Use clear names.

---

# 43. Git Safety

Before editing:

```bash
git status
git branch --show-current
git diff
```

Never destroy existing local changes.

Never use destructive commands such as:

```bash
git reset --hard
git clean -fd
git checkout -- .
```

unless I explicitly instruct you to do so.

Create logical commits when appropriate.

Do not modify the reference repositories.

---

# 44. Refactor Strategy

Do this incrementally.

## Phase 1 — Baseline

```text
inspect
document current architecture
run existing tests
record current status
```

## Phase 2 — Architecture

```text
AppContext
AppShell
router
models
services
repositories
events
```

## Phase 3 — MediaStore

```text
remove obsolete scanner implementation
integrate current flet-media-scanner
MediaStoreService
permission handling
MediaStore-backed library
```

## Phase 4 — UI system

```text
theme
typography
components
states
responsive navigation
```

## Phase 5 — Screens

```text
Home
Downloads
Player
Settings
About
```

## Phase 6 — Quality

```text
tests
lint
type checks
build
Android validation
desktop validation
```

Do not perform all changes in one uncontrolled rewrite.

---

# 45. Validation After Each Phase

After each major phase:

1. run relevant tests;
2. inspect errors;
3. inspect the diff;
4. fix regressions;
5. continue only when the current phase is stable.

Do not defer all debugging to the end.

---

# 46. Required End-to-End Test

The final product must support this complete journey:

```text
Launch Vidsaver
      ↓
Home screen appears
      ↓
Paste/share video URL
      ↓
URL is validated
      ↓
Start download
      ↓
Progress is displayed
      ↓
Download completes
      ↓
File is published to Android MediaStore
      ↓
Temporary source is cleaned up
      ↓
Download appears in Downloads
      ↓
Metadata is available
      ↓
Video can be played
      ↓
Video can be deleted
      ↓
Library updates
```

Verify this flow rather than only checking individual Python functions.

---

# 47. Android-Specific Acceptance Criteria

Verify:

```text
MediaStore initialization works
flet-media-scanner extension is packaged
save_video works
list/get_assets works
delete works
permissions behave correctly
content_uri is persisted
temporary files are removed
library survives app restart
library reconciles with MediaStore
```

If a device/emulator is unavailable, clearly distinguish:

```text
verified locally
verified by unit test
not device-tested
```

Never claim device validation that was not performed.

---

# 48. Desktop Acceptance Criteria

Verify:

```text
application starts
Home works
Downloads works
player works where supported
settings work
responsive layout works
no Android-specific code crashes desktop
```

Android-only services should degrade gracefully on other platforms.

---

# 49. Final Project Quality

At completion, inspect:

```text
final project tree
imports
dependency configuration
Flet extension configuration
tests
git diff
```

Look specifically for:

```text
old duplicated MediaScanner
dead files
unused modules
duplicated UI components
old architecture remnants
incorrect imports
hard-coded paths
hard-coded platform assumptions
stale documentation
```

Remove obsolete code only after verifying it is no longer referenced.

---

# 50. Documentation

Update documentation to reflect the final architecture.

At minimum ensure:

```text
README.md
development instructions
build instructions
Android/MediaStore setup
architecture overview
```

Do not document features that were not implemented.

---

# 51. Do Not Overengineer

Use the smallest architecture that gives clear separation.

Do not add:

```text
unnecessary dependency injection framework
complex state-management framework
database
network abstraction framework
generic plugin system
```

unless the existing project genuinely needs it.

Use Python/Flet primitives where they are sufficient.

---

# 52. Final Engineering Principles

Throughout the implementation:

```text
Inspect before editing.

Preserve working functionality.

Separate UI from business logic.

Keep native Android details behind MediaStoreService.

Keep yt-dlp behind DownloadService.

Keep persistence behind repositories.

Use typed models.

Use events for long-running operations.

Keep mobile UX first-class.

Use Video-Downloader as an architectural/design reference, not as a template to clone.

Use flet-media-scanner as the source of truth for MediaStore behavior.

Do not duplicate native functionality.

Do not introduce unnecessary dependencies.

Do not claim successful tests/builds without actually running them.
```

---

# 53. Final Deliverable

The final local workspace should contain a **coherent Vidsaver 2.x implementation**, not merely an architectural proposal.

At the end, report:

```text
1. What architecture changed
2. What files were added
3. What files were moved/refactored
4. What obsolete files were removed
5. How MediaStore integration changed
6. What UI changed
7. What tests were run
8. What builds were run
9. What could not be device-tested
10. Any remaining known issues
```

Do not stop after producing a plan.

**Inspect → implement → test → fix → validate → summarize.**
