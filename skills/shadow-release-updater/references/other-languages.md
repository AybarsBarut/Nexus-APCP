# Client updaters for other stacks

_Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP_

All clients implement the same contract, so one manifest serves every platform:

1. GET manifest → `apps.<appId>.channels.<channel>`.
2. Compare `latest` with the running version (semver, ignore `-pre`/`+build` when comparing).
3. **Verify release signature** of `releases[latest].assets[<platform>]`
   (ECDSA P-256 / SHA-256, DER, message `shadow-release/v1|appId|version|channel|platform|sha256|size`)
   with the embedded public key. Reject if missing or invalid.
4. Mandatory if policy=mandatory, `release.mandatory`, or current < `minSupportedVersion`.
5. Download (`url`, or `apiUrl` + `Accept: application/octet-stream` + token for private repos;
   send the token only to `api.github.com`, never to the redirect host).
6. SHA-256 of the file must equal `sha256`. Then install per platform; keep a backup and roll back on failure.
7. Put the signature header on top of every generated file.

| Stack | Recommended approach | Crypto for step 3 |
|---|---|---|
| **C++ (Qt6)** | `QNetworkAccessManager` + `QCryptographicHash::Sha256`; hand install to `Update-Client.ps1` / `update-client.sh` (an exe cannot overwrite itself while running on Windows). Qt Installer Framework is an alternative for installer-based apps. | OpenSSL `EVP_DigestVerify` with `EVP_PKEY` from PEM |
| **C++ (plain / SDL / custom engine)** | libcurl + nlohmann/json; same external updater hand-off | OpenSSL, mbedTLS `mbedtls_pk_verify`, or Windows BCrypt (`BCryptVerifySignature`, needs DER→r‖s) |
| **Rust** | `reqwest` + `serde_json` + `sha2`; `self-replace` crate to swap the running binary | `p256` crate (`ecdsa::VerifyingKey::from_public_key_pem`, `Signature::from_der`) |
| **Python (PyInstaller/Nuitka builds)** | `requests` + `hashlib`; replace the frozen exe via the external updater script | `cryptography`: `load_pem_public_key(...).verify(sig, msg, ec.ECDSA(hashes.SHA256()))` |
| **Electron** | Own module using `net`/`fetch` + `crypto`; install the NSIS/zip asset with the external updater. (`electron-updater` "generic" provider can point at the release repo but uses its own `latest.yml`, so you'd publish both.) | Node `crypto.verify('sha256', msg, publicKeyPem, sig)` (DER by default) |
| **Tauri** | Built-in updater uses minisign (Ed25519) and its own JSON. Either publish a Tauri `latest.json` next to `manifest.json`, or implement the contract in Rust (above). | `p256` crate |
| **Flutter / Dart** | `http` + `crypto`; Android: reuse `AppUpdater.kt` through a platform channel; desktop: external updater script | `pointycastle` `ECDSASigner` (DER parse) or platform channel |
| **Unity** | `UnityWebRequest` + `Newtonsoft.Json`; Windows standalone → `Update-Client.ps1`; Android/Quest → `AppUpdater.kt` as an `.aar` plugin called via `AndroidJavaObject` | .NET `ECDsa` where the scripting backend supports it, else BouncyCastle (`SignerUtilities.GetSigner("SHA-256withECDSA")`) |
| **Unreal Engine 5** | `FHttpModule` + `FJsonSerializer` + `FSHA256Signature`/OpenSSL (engine ships OpenSSL on desktop); launch external updater, then `FPlatformMisc::RequestExit` | OpenSSL `EVP_DigestVerify` |
| **Go** | `net/http` + `crypto/sha256`; `minio/selfupdate` to apply | `crypto/ecdsa.VerifyASN1` (DER) |
| **Java / Kotlin desktop (JVM)** | `HttpClient` + `MessageDigest`; external updater for the jar/exe | `Signature.getInstance("SHA256withECDSA")` |
| **Swift (macOS / iOS)** | macOS: `URLSession` + `CryptoKit`, or Sparkle (has its own EdDSA appcast). iOS cannot self-update outside the App Store / TestFlight / MDM — only show "new version available". | `P256.Signing.PublicKey(pemRepresentation:)`, `P256.Signing.ECDSASignature(derRepresentation:)` |
| **.NET MAUI / WPF / WinForms** | `templates/csharp/AutoUpdater.cs` | .NET `ECDsa.ImportFromPem` |

Platform notes:
- **Windows**: a running exe cannot replace itself → always hand off to `Update-Client.ps1`
  (or a small helper exe) that waits for exit, swaps, restarts. Sign exes with Authenticode
  if you can; SmartScreen warns on unsigned installers.
- **Android / Android TV / Quest**: no silent install for normal apps; "mandatory" = blocking
  screen. Same keystore forever; `versionCode` must increase.
- **Linux**: prefer AppImage (single file swap) or tar.gz into a user-writable dir.
- **macOS**: replacing a notarized `.app` bundle needs the new bundle notarized too.
