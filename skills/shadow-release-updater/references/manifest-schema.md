# manifest.json schema (v1)

_Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP_

```jsonc
{
  "schema": 1,                                   // required
  "updateSystem": "Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP",  // required, exact
  "signing": {                                   // present when releases are signed (default)
    "alg": "ECDSA-P256-SHA256",
    "format": "shadow-release/v1",
    "keyId": "3f9a…"                             // first 16 bytes (hex) of SHA-256(public key DER)
  },
  "apps": {
    "<appId>": {                                 // lowercase [a-z0-9._-]; several apps may share one repo
      "channels": {
        "<channel>": {                           // "stable", "beta", …
          "latest": "1.4.0",                     // must exist in releases
          "minSupportedVersion": "1.2.0",        // optional kill switch: older clients are forced to update
          "releases": {                          // newest first
            "1.4.0": {
              "date": "2026-12-18",
              "tag": "<appId>-v1.4.0",           // GitHub Release tag in the release repo
              "mandatory": false,
              "notes": "text shown to users",
              "assets": {
                "<platform>": {                  // windows-x64, android, linux-x64, quest, …
                  "file": "<appId>-1.4.0-<platform>.<ext>",
                  "sha256": "64 lowercase hex",
                  "size": 12345678,
                  "url": "browser download URL (public repos)",
                  "apiUrl": "GitHub API asset URL (private repos, Accept: application/octet-stream)",
                  "sig": "base64 DER ECDSA signature",
                  "signerCertSha256": "APK signing cert fingerprint (android only, optional)"
                }
              }
            }
          }
        }
      }
    }
  }
}
```

Rules:
- Versions are semver `MAJOR.MINOR.PATCH[-pre][+build]`; comparison uses the numeric part.
- A version is never re-published or edited in place. Fix = publish a new PATCH version.
- Tags are `<appId>-v<version>` so one release repo can hold many apps.
- Manifest URL for clients:
  - public repo: `https://raw.githubusercontent.com/<owner>/<repo>/main/manifest.json`
  - private repo: `https://api.github.com/repos/<owner>/<repo>/contents/manifest.json`
    (`Accept: application/vnd.github.raw` + token) or a proxy (see `private-access.md`).
- `raw.githubusercontent.com` is cached for up to ~5 minutes; clients may see a new release with a short delay.
