# {{RELEASE_REPO}}

Release channel for **{{APP_LIST}}**. This repository contains **no source code** —
only release documentation, the update manifest and built binaries (attached to
[GitHub Releases](https://github.com/{{RELEASE_REPO}}/releases)).

| File | Purpose |
|---|---|
| `manifest.json` | Machine-readable version list read by the in-app updater |
| `CHANGELOG.md` | Human-readable release notes |
| `docs/` | Install guides, known issues, migration notes |

## Installing

Download the file for your device from the latest release:

| Device | Asset suffix |
|---|---|
| Windows (x64) | `-windows-x64.exe` / `.zip` / `.msi` |
| Android | `-android.apk` |
| Linux | `-linux-x64.tar.gz` / `.AppImage` |

Each asset's SHA-256 is listed in `manifest.json`; the app verifies it before updating.

## Publishing (maintainers)

Releases are published from the private source repo with `release/Publish-Release.ps1`.
Do not commit binaries or source files here.

---
*Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP*
