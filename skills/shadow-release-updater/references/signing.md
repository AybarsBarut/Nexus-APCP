# Release signing — what it is and why it is used

_Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP_

Use this file when the developer asks "bu anahtar ne işe yarıyor?" / "what is this key for?".
Explain in their language and keep it short: the analogy first, then the technical part.

## The short explanation (tell the developer this)

> Uygulamanın her sürümü, **yalnızca sende bulunan gizli bir anahtarla (private key)**
> imzalanıyor. Uygulamanın içinde bu anahtarın **açık yarısı (public key)** ve onun
> **SHA-256 parmak izi** var. Uygulama güncelleme indirdiğinde imzayı açık anahtarla
> kontrol eder: imza tutuyorsa dosya gerçekten senden çıkmıştır, tutmuyorsa güncelleme
> reddedilir.
>
> Biri APK'yı tersine mühendislikle açarsa yalnızca açık anahtarı bulur. Açık anahtarla
> imza **doğrulanabilir ama atılamaz**, tıpkı bir mühür izini görmenin mührü kopyalamaya
> yetmemesi gibi. Bu yüzden sahte bir APK veya sahte bir manifest geçerli imza alamaz.

## Why not a "secret SHA-256 key" embedded in the app?

Any secret compiled into an exe/apk (HMAC key, AES key, "hashed key") can be extracted
with jadx, apktool, Frida or a debugger. Hashing it with SHA-256 does not help: the app must
hold whatever value it compares against, so the attacker holds it too. Only **asymmetric**
signatures solve this. The secret part never ships.

## What is used

| Item | Where it lives | Secret? |
|---|---|---|
| `release-signing.private.pem` (ECDSA P-256) | Developer's backup + CI secret `SHADOW_SIGNING_KEY_PEM` | **YES** |
| `release-signing.public.pem` | Embedded in the app (`{{RELEASE_PUBLIC_KEY_PEM}}`) | No |
| `keyId` = SHA-256 of the public key (first 16 bytes hex) | Manifest `signing.keyId`, app logs | No |
| `sig` per asset | Manifest | No |
| Android keystore (`.jks`) for `apksigner` | Developer's backup + CI secret | **YES** |
| `signerCertSha256` (APK certificate fingerprint) | Manifest | No |

Signed message (UTF-8, byte-exact on every platform):

```
shadow-release/v1|<appId>|<version>|<channel>|<platform>|<sha256 lowercase hex>|<size>
```

Signature: ECDSA P-256 over SHA-256, DER encoded, base64 in `sig`.

## Two layers on Android

1. **Release signature** (this skill): proves the manifest entry (version, file hash, size)
   was published by the developer. Protects against a hijacked release repo, a swapped
   asset, or a man-in-the-middle manifest.
2. **APK signing certificate** (Android's own `apksigner` v2/v3 signature with the
   keystore): Android refuses to install an update signed with a different certificate.
   The updater also compares the downloaded APK's certificate SHA-256 with the installed
   app's own before launching the installer.

Both keys are needed. Losing either one breaks updates.

## Backup advice (always give this when generating keys)

- Make **two** copies of the private key and the Android keystore + passwords:
  1. Password manager (secure note / attachment), e.g. Bitwarden, 1Password, KeePassXC.
  2. Offline: encrypted USB drive (VeraCrypt/BitLocker) or a printed copy kept safe.
- Never commit them. `New-SigningKey.ps1` writes outside the repo (`~/.shadow-release/`).
- CI: store as encrypted secrets only (`SHADOW_SIGNING_KEY_PEM`, `ANDROID_KEYSTORE_B64`).
- **Lost key** → installed apps cannot verify new releases; users must reinstall a build
  that carries a new public key.
- **Leaked key** → rotate: generate a new pair, ship a version that trusts old + new
  public keys, sign from then on with the new one, drop the old key in the next version.

## Generating keys

```powershell
pwsh scripts/New-SigningKey.ps1 -OutDir "$HOME/.shadow-release/<appId>"
```

or with OpenSSL:

```bash
openssl ecparam -name prime256v1 -genkey -noout | openssl pkcs8 -topk8 -nocrypt -out release-signing.private.pem
openssl ec -in release-signing.private.pem -pubout -out release-signing.public.pem
openssl ec -pubin -in release-signing.public.pem -outform DER | sha256sum   # public key fingerprint
```

Android keystore (if the project has none):

```bash
keytool -genkeypair -v -keystore release.jks -alias release -keyalg EC -groupname secp256r1 -validity 10000
```
