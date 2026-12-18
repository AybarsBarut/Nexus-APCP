# ==========================================================
#  Update System developed for Nexus-APCP
#  https://github.com/AybarsBarut/Nexus-APCP
#  nexus-apcp · shadow-release-updater · Publish-Release.ps1
# ==========================================================
<#
.SYNOPSIS
  Publishes a new version to a code-free release repo (Shadow mode) or to the
  project's own repo (Embedded mode): uploads binaries as GitHub Release assets,
  updates manifest.json and CHANGELOG.md, commits and pushes.

.REQUIREMENTS
  PowerShell 7+, git, GitHub CLI (gh) authenticated with contents:write on the release repo.

.EXAMPLE  (Shadow mode, private source repo -> separate release repo)
  pwsh release/Publish-Release.ps1 -AppId myapp -Version 1.4.0 -ReleaseRepo me/myapp-releases `
    -Artifacts @{ "windows-x64" = "build/MyApp-Setup.exe"; "android" = "app-release.apk" } `
    -Notes "Fixed crash on startup" -MinSupportedVersion 1.2.0

.EXAMPLE  (Embedded mode, public repo)
  pwsh release/Publish-Release.ps1 -AppId myapp -Version 1.4.0 -ReleaseRepo me/myapp `
    -LocalRepo . -ManifestPath release/manifest.json -Artifacts @{ "windows-x64" = "dist/MyApp.zip" }
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[a-z0-9][a-z0-9._-]*$')][string]$AppId,
    [Parameter(Mandatory)][ValidatePattern('^\d+\.\d+\.\d+([-+][0-9A-Za-z.-]+)?$')][string]$Version,
    [Parameter(Mandatory)][ValidatePattern('^[^/\s]+/[^/\s]+$')][string]$ReleaseRepo,
    [Parameter(Mandatory)][hashtable]$Artifacts,          # platformKey -> local file path
    [string]$Channel = 'stable',
    [string]$Notes = '',
    [switch]$Mandatory,
    [string]$MinSupportedVersion,
    [string]$ManifestPath = 'manifest.json',              # path inside the repo that holds the manifest
    [string]$LocalRepo,                                   # use an existing local clone (Embedded mode: '.')
    [string]$SigningKeyPath,                              # release-signing.private.pem (or env SHADOW_SIGNING_KEY_PEM)
    [switch]$Unsigned,                                    # NOT recommended: publish without signatures
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$Signature = 'Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP'

function Write-Step($msg) { Write-Host "[shadow-release] $msg" -ForegroundColor Cyan }
function Assert-Tool($name) { if (-not (Get-Command $name -ErrorAction SilentlyContinue)) { throw "$name not found in PATH." } }

if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'PowerShell 7+ is required (pwsh).' }
Assert-Tool git; Assert-Tool gh

# ---------- 0. Load signing key (ECDSA P-256 / SHA-256) ----------
$signer = $null; $keyId = $null
if (-not $Unsigned) {
    $pem = if ($env:SHADOW_SIGNING_KEY_PEM) { $env:SHADOW_SIGNING_KEY_PEM }
           elseif ($SigningKeyPath) { Get-Content -LiteralPath $SigningKeyPath -Raw }
           else { throw 'No signing key. Pass -SigningKeyPath or set SHADOW_SIGNING_KEY_PEM (create one with New-SigningKey.ps1), or use -Unsigned.' }
    $signer = [System.Security.Cryptography.ECDsa]::Create()
    $signer.ImportFromPem($pem)
    if ($signer.KeySize -ne 256) { throw 'Signing key must be ECDSA P-256.' }
    $fp = [System.Security.Cryptography.SHA256]::HashData($signer.ExportSubjectPublicKeyInfo())
    $keyId = ([Convert]::ToHexString($fp)).ToLowerInvariant().Substring(0, 32)
    Write-Step "Signing with keyId $keyId"
}
function Get-AssetSignature([string]$platform, [string]$sha, [long]$size) {
    # Canonical message — must match every client verifier byte for byte
    $msg = "shadow-release/v1|$AppId|$Version|$Channel|$platform|$sha|$size"
    $sig = $signer.SignData([Text.Encoding]::UTF8.GetBytes($msg),
        [System.Security.Cryptography.HashAlgorithmName]::SHA256,
        [System.Security.Cryptography.DSASignatureFormat]::Rfc3279DerSequence)
    [Convert]::ToBase64String($sig)
}

# ---------- 1. Validate artifacts ----------
$tag = "$AppId-v$Version"
$staging = Join-Path ([IO.Path]::GetTempPath()) "shadow-release-$tag-$([guid]::NewGuid().ToString('N').Substring(0,8))"
New-Item -ItemType Directory -Path $staging | Out-Null

$assetInfo = [ordered]@{}
foreach ($platform in $Artifacts.Keys) {
    if ($platform -notmatch '^[a-z0-9]+(-[a-z0-9]+)*$') { throw "Invalid platform key '$platform' (use e.g. windows-x64, android)." }
    $src = Resolve-Path -LiteralPath $Artifacts[$platform] -ErrorAction Stop
    $ext = [IO.Path]::GetExtension($src)
    # Unique asset name per platform so one release can hold all platforms
    $assetName = "$AppId-$Version-$platform$ext"
    $dst = Join-Path $staging $assetName
    Copy-Item -LiteralPath $src -Destination $dst
    $hash = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()
    $size = (Get-Item -LiteralPath $dst).Length
    $assetInfo[$platform] = [ordered]@{ file = $assetName; sha256 = $hash; size = $size; path = $dst }
    if ($signer) { $assetInfo[$platform]['sig'] = Get-AssetSignature $platform $hash $size }
    # Android: record the APK signing certificate fingerprint (apksigner from build-tools)
    if ($ext -eq '.apk' -and (Get-Command apksigner -ErrorAction SilentlyContinue)) {
        $certLine = apksigner verify --print-certs $dst | Select-String 'certificate SHA-256 digest:' | Select-Object -First 1
        if ($LASTEXITCODE -ne 0) { throw "apksigner verify failed for $assetName (APK not signed?)" }
        if ($certLine) { $assetInfo[$platform]['signerCertSha256'] = ($certLine.Line -split ':\s*')[-1].Trim().ToLowerInvariant() }
    }
    Write-Step "$platform -> $assetName  sha256=$hash  ($size bytes)"
}

# ---------- 2. Get the repo that holds the manifest ----------
if ($LocalRepo) {
    $repoDir = (Resolve-Path -LiteralPath $LocalRepo).Path
} else {
    $repoDir = Join-Path $staging 'repo'
    Write-Step "Cloning $ReleaseRepo"
    gh repo clone $ReleaseRepo $repoDir -- --depth 1 --quiet
    if ($LASTEXITCODE -ne 0) { throw "Clone failed for $ReleaseRepo" }
}

# Guard: a shadow release repo must not contain source code
if (-not $LocalRepo) {
    $codeLike = git -C $repoDir ls-files | Where-Object { $_ -match '\.(cs|cpp|cc|c|h|hpp|kt|java|rs|py|js|ts|go|swift|gradle|csproj|sln|uproject)$' }
    if ($codeLike) { throw "Release repo contains source-like files; refusing to publish:`n$($codeLike -join "`n")" }
}

$manifestFile = Join-Path $repoDir $ManifestPath
if (Test-Path -LiteralPath $manifestFile) {
    $manifest = Get-Content -LiteralPath $manifestFile -Raw | ConvertFrom-Json -AsHashtable
} else {
    New-Item -ItemType Directory -Force -Path (Split-Path $manifestFile) | Out-Null
    $manifest = [ordered]@{ schema = 1; updateSystem = $Signature; apps = [ordered]@{} }
}
$manifest['updateSystem'] = $Signature
if ($signer) {
    if ($manifest.ContainsKey('signing') -and $manifest.signing.keyId -and $manifest.signing.keyId -ne $keyId) {
        Write-Warning "Manifest was signed with keyId $($manifest.signing.keyId); now $keyId. Clients must trust the new key (key rotation)."
    }
    $manifest['signing'] = [ordered]@{ alg = 'ECDSA-P256-SHA256'; format = 'shadow-release/v1'; keyId = $keyId }
}
if (-not $manifest.ContainsKey('apps')) { $manifest['apps'] = [ordered]@{} }
if (-not $manifest.apps.ContainsKey($AppId)) { $manifest.apps[$AppId] = [ordered]@{ channels = [ordered]@{} } }
$app = $manifest.apps[$AppId]
if (-not $app.channels.ContainsKey($Channel)) { $app.channels[$Channel] = [ordered]@{ latest = $null; minSupportedVersion = $null; releases = [ordered]@{} } }
$ch = $app.channels[$Channel]
if ($ch.releases.ContainsKey($Version)) { throw "Version $Version already exists in channel '$Channel'." }

function ConvertTo-CmpVersion([string]$v) { [version](($v -split '[-+]')[0]) }
if ($ch.latest -and (ConvertTo-CmpVersion $Version) -le (ConvertTo-CmpVersion $ch.latest)) {
    throw "Version $Version is not newer than latest $($ch.latest)."
}

if ($DryRun) {
    Write-Step 'DRY RUN — nothing uploaded or pushed.'
    $assetInfo.GetEnumerator() | ForEach-Object { "{0,-14} {1}" -f $_.Key, $_.Value.file }
    Remove-Item -Recurse -Force $staging
    return
}

# ---------- 3. Create GitHub Release + upload assets ----------
$notesFile = Join-Path $staging 'notes.md'
"$Notes`n`n---`n_${Signature}_" | Set-Content -LiteralPath $notesFile -Encoding utf8
$prereleaseFlag = if ($Channel -ne 'stable') { '--prerelease' } else { $null }
$files = $assetInfo.Values | ForEach-Object { $_.path }
Write-Step "Creating release $tag on $ReleaseRepo"
$ghArgs = @('release', 'create', $tag, '--repo', $ReleaseRepo, '--title', "$AppId $Version", '--notes-file', $notesFile) + $files
if ($prereleaseFlag) { $ghArgs += $prereleaseFlag }
gh @ghArgs
if ($LASTEXITCODE -ne 0) { throw 'gh release create failed.' }

$rel = gh api "repos/$ReleaseRepo/releases/tags/$tag" | ConvertFrom-Json
foreach ($platform in @($assetInfo.Keys)) {
    $a = $rel.assets | Where-Object name -eq $assetInfo[$platform].file
    if (-not $a) { throw "Uploaded asset not found for $platform" }
    $assetInfo[$platform]['url'] = $a.browser_download_url   # public download
    $assetInfo[$platform]['apiUrl'] = $a.url                 # private download (Accept: application/octet-stream + token)
    $assetInfo[$platform].Remove('path')
}

# ---------- 4. Update manifest ----------
$release = [ordered]@{
    date      = (Get-Date).ToUniversalTime().ToString('yyyy-MM-dd')
    tag       = $tag
    mandatory = [bool]$Mandatory
    notes     = $Notes
    assets    = $assetInfo
}
# newest first
$newReleases = [ordered]@{ $Version = $release }
foreach ($k in $ch.releases.Keys) { $newReleases[$k] = $ch.releases[$k] }
$ch['releases'] = $newReleases
$ch['latest'] = $Version
if ($MinSupportedVersion) { $ch['minSupportedVersion'] = $MinSupportedVersion }

$manifest | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath $manifestFile -Encoding utf8

# ---------- 5. Update CHANGELOG ----------
$changelog = Join-Path (Split-Path $manifestFile) 'CHANGELOG.md'
$entry = "## [$AppId $Version] - $($release.date) ($Channel)$(if ($Mandatory) { ' — MANDATORY' })`n`n$Notes`n`n"
if (Test-Path -LiteralPath $changelog) {
    $old = Get-Content -LiteralPath $changelog -Raw
    if ($old -match '(?s)^(# .*?\n\n)(.*)$') { $new = $Matches[1] + $entry + $Matches[2] } else { $new = $entry + $old }
} else {
    $new = "# Changelog`n`n$entry`n_${Signature}_`n"
}
Set-Content -LiteralPath $changelog -Value $new -Encoding utf8 -NoNewline

# ---------- 6. Commit & push ----------
git -C $repoDir add -- $ManifestPath ([IO.Path]::GetRelativePath($repoDir, $changelog))
git -C $repoDir commit -m "release: $AppId $Version ($Channel)" -m $Signature
if ($LASTEXITCODE -ne 0) { throw 'git commit failed.' }
git -C $repoDir push
if ($LASTEXITCODE -ne 0) { throw 'git push failed.' }

Remove-Item -Recurse -Force $staging
Write-Step "Published $AppId $Version to $ReleaseRepo ($Channel). $Signature"
