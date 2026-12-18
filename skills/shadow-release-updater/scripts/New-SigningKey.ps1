# ==========================================================
#  Update System developed for Nexus-APCP
#  https://github.com/AybarsBarut/Nexus-APCP
#  nexus-apcp · shadow-release-updater · New-SigningKey.ps1
# ==========================================================
<#
.SYNOPSIS
  Creates the release signing key pair (ECDSA P-256, SHA-256).

  release-signing.private.pem  -> SECRET. Signs every release. Never commit, never ship.
  release-signing.public.pem   -> embed in the app. Safe to publish.
  keyId                        -> SHA-256 fingerprint of the public key (first 16 bytes, hex).

  Why asymmetric: anything embedded in an exe/apk can be extracted by reverse
  engineering. With this scheme only the PUBLIC key is inside the app; it can verify
  signatures but cannot create them. A forged APK cannot get a valid signature without
  the private key, which only exists in the developer's backup.

.REQUIREMENTS  PowerShell 7.3+ (.NET 7 PEM export)
.EXAMPLE       pwsh New-SigningKey.ps1 -OutDir "$HOME/.shadow-release/myapp"
#>
[CmdletBinding()]
param(
    [string]$OutDir = (Join-Path $HOME '.shadow-release'),
    [switch]$Force
)
$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSVersion -lt [version]'7.3') { throw 'PowerShell 7.3+ required.' }

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$priv = Join-Path $OutDir 'release-signing.private.pem'
$pub  = Join-Path $OutDir 'release-signing.public.pem'
if ((Test-Path $priv) -and -not $Force) { throw "Key already exists at $priv (use -Force to overwrite — this breaks updates for all installed clients!)." }

$ec = [System.Security.Cryptography.ECDsa]::Create([System.Security.Cryptography.ECCurve+NamedCurves]::nistP256)
Set-Content -LiteralPath $priv -Value $ec.ExportPkcs8PrivateKeyPem() -NoNewline
Set-Content -LiteralPath $pub  -Value $ec.ExportSubjectPublicKeyInfoPem() -NoNewline
$spki = $ec.ExportSubjectPublicKeyInfo()
$fp = [System.Security.Cryptography.SHA256]::HashData($spki)
$keyId = ([Convert]::ToHexString($fp)).ToLowerInvariant().Substring(0, 32)
$fullFp = ([Convert]::ToHexString($fp)).ToLowerInvariant()

if (-not $IsWindows) { chmod 600 $priv }
else { icacls $priv /inheritance:r /grant:r "$($env:USERNAME):(R,W)" | Out-Null }

Write-Host @"

Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP — release signing key created

  Private key : $priv
  Public key  : $pub
  Public key SHA-256 fingerprint : $fullFp
  keyId                          : $keyId

!! BACK UP THE PRIVATE KEY NOW !!
  - Store it in a password manager (Bitwarden/1Password secure note) AND an offline
    copy (encrypted USB / printed). Keep it OUT of every git repo.
  - For CI: save it as a secret (e.g. SHADOW_SIGNING_KEY_PEM), never as a file in the repo.
  - If you lose it, installed apps can no longer verify new releases: you would have to
    ship a new public key through a manual reinstall.
  - If it leaks, rotate: new key pair, ship an app version trusting both keys, then drop the old one.
"@ -ForegroundColor Yellow
