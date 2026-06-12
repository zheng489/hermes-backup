# Download Corruption Diagnosis for Electron Portable EXEs

> Discovered June 2026 — a user installed `hermes-desktop-portable.exe` from
> GitHub Releases but it would not launch (double-click did nothing, exit code 2
> from terminal). Root cause: the GitHub download silently appended ~832KB of
> garbage data to the end of the file, corrupting the NSIS self-extracting
> archive's internal DLL plugins.

## The Problem

GitHub Releases can be unreliable from some Chinese ISPs. Downloads finish
successfully (no HTTP error) but the file is slightly **larger** than the
original GitHub asset. The extra data at the end of the file corrupts the
NSIS archive's decompressor plugins (`nsis7z.dll`, `StdUtils.dll`), causing
immediate silent exit.

## How to Diagnose

The file you downloaded will look like it works at a glance:

```
D:\HermesDesktop\hermes-desktop-portable.exe  132,632,648 bytes   (BAD)
```

The correct file from GitHub:

```
hermes-desktop-0.5.6-portable.exe  131,780,680 bytes   (GOOD)
```

Difference: ~851,968 bytes (832 KB) of tail data.

## How to Verify

### Method 1: File Size Comparison

Fetch the release info:

```bash
curl -sL https://api.github.com/repos/fathah/hermes-desktop/releases/latest \
  | python -c "import json,sys; d=json.load(sys.stdin); [print(f'{a[\"name\"]}: {a[\"size\"]:,} bytes') for a in d.get('assets',[])]"
```

Then compare:

```bash
ls -la D:\HermesDesktop\hermes-desktop-portable.exe
```

### Method 2: 7-Zip Archive Integrity Check

Requires 7-Zip installed (e.g. `D:\7-Zip\7z.exe`):

```bash
7z l D:\HermesDesktop\hermes-desktop-portable.exe
```

**Clean output** = no warnings, 4 files listed:
- `$PLUGINSDIR\System.dll`
- `$PLUGINSDIR\app-64.7z` (131MB)
- `$PLUGINSDIR\nsis7z.dll` (~237KB)
- `$PLUGINSDIR\StdUtils.dll` (~45KB)

**Corrupted output** = warning about "data after the end of archive" and
`ERROR: Data Error` on nsis7z.dll and StdUtils.dll.

## How to Fix

Delete the corrupted file and re-download:

```bash
curl -L -o D:\HermesDesktop\hermes-desktop-portable.exe \
  https://github.com/fathah/hermes-desktop/releases/download/v0.5.6/hermes-desktop-0.5.6-portable.exe
```

This takes ~2-3 minutes at typical speeds (~800KB/s from working connections).
Verify with `7z l` after download.

## Affected Files

Any Electron portable EXE from GitHub Releases is potentially vulnerable to
this kind of corruption — not just hermes-desktop. The same diagnostic process
applies to any NSIS-based portable .exe download.

## References

- GitHub API: `https://api.github.com/repos/fathah/hermes-desktop/releases/latest`
- Download URL pattern: `https://github.com/<owner>/<repo>/releases/download/<tag>/<filename>`
- electron-app-analysis skill: Section "Quick-Check: Portable EXE Download Corruption (Windows)"
