# ==========================================================
#  Update System developed for Nexus-APCP
#  https://github.com/AybarsBarut/Nexus-APCP
#  nexus-apcp · shadow-release-updater · Update-Client.ps1
# ==========================================================
<#
.SYNOPSIS
  Windows client updater. Reads the release manifest, compares versions, downloads the
  asset for this platform, verifies SHA-256, installs and restarts the app.
  Works with Windows PowerShell 5.1 and PowerShell 7+.

.POLICY
  mandatory : install without asking, cannot be skipped
  prompted  : ask "Update now / Later"
  manual    : same as prompted, intended to be launched from a Settings button
  silent    : download in background, apply on next launch (-ApplyStaged at startup)
  A release flagged "mandatory" or a current version below minSupportedVersion is always
  treated as mandatory.

.EXIT CODES
  0 up to date / user declined · 10 update installed · 11 update staged (silent)
  20 update available (-CheckOnly) · 1 error

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File Update-Client.ps1 -AppId myapp `
    -ManifestUrl "https://raw.githubusercontent.com/me/myapp-releases/main/manifest.json" `
    -CurrentVersion 1.3.2 -InstallDir "$env:LOCALAPPDATA\MyApp" -ExeName MyApp.exe -Policy prompted
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$AppId,
    [Parameter(Mandatory)][string]$ManifestUrl,      # raw URL (public) or GitHub contents API URL (private)
    [string]$CurrentVersion,                         # if empty, read from <InstallDir>\<ExeName> file version
    [string]$InstallDir = (Split-Path -Parent $PSCommandPath),
    [string]$ExeName,
    [string]$Platform = $(if ($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') { 'windows-arm64' } else { 'windows-x64' }),
    [string]$Channel = 'stable',
    [ValidateSet('mandatory', 'prompted', 'manual', 'silent')][string]$Policy = 'prompted',
    [string]$InstallerArgs = '/S /VERYSILENT /SUPPRESSMSGBOXES /NORESTART',  # for .exe installers (NSIS/Inno)
    [string]$TokenEnvVar,                            # name of env var holding a read-only token (private repo only)
    [string]$PublicKeyPem,                           # release-signing.public.pem content (embed in app). If set, unsigned/invalid releases are rejected.
    [string]$PublicKeyPath,                          # alternative: path to the public key file shipped with the app
    [switch]$CheckOnly,
    [switch]$ApplyStaged,                            # call at app startup to apply a silently staged update
    [switch]$NoRestart
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Signature = 'Update System developed for Nexus-APCP - https://github.com/AybarsBarut/Nexus-APCP'

$dataDir = Join-Path $env:LOCALAPPDATA "$AppId\updater"
$stageDir = Join-Path $dataDir 'staged'
New-Item -ItemType Directory -Force -Path $dataDir | Out-Null
$logFile = Join-Path $dataDir 'updater.log'
function Log($m) { $line = "$(Get-Date -Format s) $m"; Add-Content -LiteralPath $logFile -Value $line; Write-Host $line }
function CmpVer([string]$v) { [version](($v -split '[-+]')[0]) }

function Get-AuthHeaders([string]$accept) {
    $h = @{ 'User-Agent' = "$AppId-updater" }
    if ($accept) { $h['Accept'] = $accept }
    if ($TokenEnvVar) {
        $t = [Environment]::GetEnvironmentVariable($TokenEnvVar)
        if ($t) { $h['Authorization'] = "Bearer $t"; $h['X-GitHub-Api-Version'] = '2022-11-28' }
    }
    return $h
}

# ---------- release signature verification (ECDSA P-256 / SHA-256, works on PS 5.1 + 7) ----------
function Get-PinnedKey {
    $pem = if ($PublicKeyPem) { $PublicKeyPem } elseif ($PublicKeyPath) { Get-Content -LiteralPath $PublicKeyPath -Raw } else { return $null }
    $b64 = ($pem -replace '-----[A-Z ]+-----', '') -replace '\s', ''
    $spki = [Convert]::FromBase64String($b64)
    if ($spki.Length -ne 91 -or $spki[26] -ne 4) { throw 'Public key must be an uncompressed ECDSA P-256 SubjectPublicKeyInfo PEM.' }
    $blob = New-Object byte[] 72
    [BitConverter]::GetBytes([uint32]0x31534345).CopyTo($blob, 0)   # BCRYPT_ECDSA_PUBLIC_P256_MAGIC
    [BitConverter]::GetBytes([uint32]32).CopyTo($blob, 4)
    [Array]::Copy($spki, 27, $blob, 8, 64)                         # X || Y
    $key = [System.Security.Cryptography.CngKey]::Import($blob, [System.Security.Cryptography.CngKeyBlobFormat]::EccPublicBlob)
    $sha = [System.Security.Cryptography.SHA256]::Create()
    $keyId = (($sha.ComputeHash($spki) | ForEach-Object { $_.ToString('x2') }) -join '').Substring(0, 32)
    return @{ Ec = (New-Object System.Security.Cryptography.ECDsaCng($key)); KeyId = $keyId }
}

function ConvertFrom-DerSignature([byte[]]$der) {
    # SEQUENCE { INTEGER r, INTEGER s } -> r||s (32+32 bytes)
    if ($der[0] -ne 0x30) { throw 'Bad signature encoding.' }
    $i = 2; if ($der[1] -band 0x80) { $i = 2 + ($der[1] -band 0x7f) }
    $out = New-Object byte[] 64
    foreach ($slot in 0, 1) {
        if ($der[$i] -ne 0x02) { throw 'Bad signature encoding.' }
        $len = $der[$i + 1]; $start = $i + 2
        while ($len -gt 32 -and $der[$start] -eq 0) { $start++; $len-- }
        if ($len -gt 32) { throw 'Bad signature encoding.' }
        [Array]::Copy($der, $start, $out, ($slot * 32) + (32 - $len), $len)
        $i = $start + $len
    }
    return $out
}

function Test-AssetSignature($pinned, $manifest, [string]$version, [string]$platform, $asset) {
    if (-not $asset.sig) { throw 'Release is not signed but this app requires signed updates. Update aborted.' }
    if ($manifest.signing -and $manifest.signing.keyId -and $manifest.signing.keyId -ne $pinned.KeyId) {
        Log "Warning: manifest keyId $($manifest.signing.keyId) differs from pinned $($pinned.KeyId)"
    }
    $msg = "shadow-release/v1|$AppId|$version|$Channel|$platform|$($asset.sha256.ToLowerInvariant())|$($asset.size)"
    $data = [Text.Encoding]::UTF8.GetBytes($msg)
    $sig = ConvertFrom-DerSignature ([Convert]::FromBase64String($asset.sig))
    if (-not $pinned.Ec.VerifyData($data, $sig, [System.Security.Cryptography.HashAlgorithmName]::SHA256)) {
        throw 'Release signature INVALID — the manifest or asset was not published by the app developer. Update aborted.'
    }
    Log "Signature OK (keyId $($pinned.KeyId))"
}

function Confirm-Update($version, $notes, [bool]$mandatory) {
    Add-Type -AssemblyName System.Windows.Forms
    $text = "$AppId $version is available.`n`n$notes`n`n$Signature"
    if ($mandatory) {
        [System.Windows.Forms.MessageBox]::Show("$text`n`nThis update is required and will be installed now.", "$AppId update", 'OK', 'Information') | Out-Null
        return $true
    }
    $r = [System.Windows.Forms.MessageBox]::Show("$text`n`nUpdate now?", "$AppId update", 'YesNo', 'Question')
    return ($r -eq 'Yes')
}

function Stop-App {
    if (-not $ExeName) { return }
    $name = [IO.Path]::GetFileNameWithoutExtension($ExeName)
    $procs = Get-Process -Name $name -ErrorAction SilentlyContinue
    if ($procs) {
        Log "Waiting for $ExeName to exit"
        $procs | ForEach-Object { $_.CloseMainWindow() | Out-Null }
        $procs | Wait-Process -Timeout 20 -ErrorAction SilentlyContinue
        $procs | Where-Object { -not $_.HasExited } | Stop-Process -Force -ErrorAction SilentlyContinue
    }
}

function Install-Asset([string]$file) {
    $ext = [IO.Path]::GetExtension($file).ToLowerInvariant()
    Stop-App
    switch ($ext) {
        '.msi' {
            $p = Start-Process msiexec.exe -ArgumentList "/i `"$file`" /qn /norestart" -Wait -PassThru
            if ($p.ExitCode -ne 0) { throw "msiexec exit code $($p.ExitCode)" }
        }
        '.exe' {
            if ($ExeName -and ([IO.Path]::GetFileName($file) -notmatch '(?i)setup|install')) {
                # portable exe: swap with backup
                $target = Join-Path $InstallDir $ExeName
                Copy-Item -LiteralPath $target -Destination "$target.bak" -Force -ErrorAction SilentlyContinue
                try { Copy-Item -LiteralPath $file -Destination $target -Force }
                catch { if (Test-Path "$target.bak") { Copy-Item "$target.bak" $target -Force }; throw }
            } else {
                $p = Start-Process -FilePath $file -ArgumentList $InstallerArgs -Wait -PassThru
                if ($p.ExitCode -ne 0) { throw "installer exit code $($p.ExitCode)" }
            }
        }
        '.zip' {
            $tmp = Join-Path $dataDir "extract-$([guid]::NewGuid().ToString('N'))"
            $bak = Join-Path $dataDir 'backup'
            Expand-Archive -LiteralPath $file -DestinationPath $tmp -Force
            # zip may contain a single top folder
            $items = @(Get-ChildItem -LiteralPath $tmp)
            $root = if ($items.Count -eq 1 -and $items[0].PSIsContainer) { $items[0].FullName } else { $tmp }
            if (Test-Path $bak) { Remove-Item -Recurse -Force $bak }
            Copy-Item -LiteralPath $InstallDir -Destination $bak -Recurse -Force
            try { Copy-Item -Path (Join-Path $root '*') -Destination $InstallDir -Recurse -Force }
            catch {
                Log "Install failed, rolling back: $_"
                Copy-Item -Path (Join-Path $bak '*') -Destination $InstallDir -Recurse -Force
                throw
            }
            finally { Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue }
        }
        default { throw "Unsupported asset type: $ext" }
    }
}

function Restart-App {
    if ($NoRestart -or -not $ExeName) { return }
    $exe = Join-Path $InstallDir $ExeName
    if (Test-Path -LiteralPath $exe) { Start-Process -FilePath $exe }
}

try {
    # ---------- apply a silently staged update ----------
    if ($ApplyStaged) {
        $meta = Join-Path $stageDir 'staged.json'
        if (-not (Test-Path $meta)) { exit 0 }
        $s = Get-Content $meta -Raw | ConvertFrom-Json
        if ((Get-FileHash -LiteralPath $s.file -Algorithm SHA256).Hash.ToLowerInvariant() -ne $s.sha256) {
            Log 'Staged file hash mismatch, discarding.'; Remove-Item -Recurse -Force $stageDir; exit 1
        }
        Log "Applying staged update $($s.version)"
        Install-Asset $s.file
        Remove-Item -Recurse -Force $stageDir
        Restart-App
        exit 10
    }

    # ---------- current version ----------
    if (-not $CurrentVersion) {
        if (-not $ExeName) { throw 'Provide -CurrentVersion or -ExeName.' }
        $CurrentVersion = (Get-Item -LiteralPath (Join-Path $InstallDir $ExeName)).VersionInfo.ProductVersion
    }

    # ---------- manifest ----------
    $accept = if ($ManifestUrl -match '^https://api\.github\.com/') { 'application/vnd.github.raw' } else { $null }
    $manifest = Invoke-RestMethod -Uri $ManifestUrl -Headers (Get-AuthHeaders $accept) -TimeoutSec 30
    if ($manifest -is [string]) { $manifest = $manifest | ConvertFrom-Json }
    $ch = $manifest.apps.$AppId.channels.$Channel
    if (-not $ch) { throw "App '$AppId' / channel '$Channel' not found in manifest." }
    $latest = $ch.latest
    Log "Current $CurrentVersion, latest $latest ($Channel, $Platform)"
    if ((CmpVer $latest) -le (CmpVer $CurrentVersion)) { Log 'Up to date.'; exit 0 }

    $rel = $ch.releases.$latest
    $asset = $rel.assets.$Platform
    if (-not $asset) { Log "No asset for $Platform in $latest."; exit 0 }

    $pinned = Get-PinnedKey
    if ($pinned) { Test-AssetSignature $pinned $manifest $latest $Platform $asset }
    else { Log 'Warning: no public key pinned; release signature not verified.' }

    $belowMin = $ch.minSupportedVersion -and ((CmpVer $CurrentVersion) -lt (CmpVer $ch.minSupportedVersion))
    $mandatory = ($Policy -eq 'mandatory') -or [bool]$rel.mandatory -or $belowMin
    if ($CheckOnly) { Log "Update available: $latest (mandatory=$mandatory)"; exit 20 }

    if (-not $mandatory -and $Policy -in 'prompted', 'manual') {
        if (-not (Confirm-Update $latest $rel.notes $false)) { Log 'User postponed.'; exit 0 }
    } elseif ($mandatory -and $Policy -ne 'silent') {
        Confirm-Update $latest $rel.notes $true | Out-Null
    }

    # ---------- download + verify ----------
    New-Item -ItemType Directory -Force -Path $stageDir | Out-Null
    $dl = Join-Path $stageDir $asset.file
    if ($TokenEnvVar -and $asset.apiUrl) {
        Invoke-WebRequest -Uri $asset.apiUrl -Headers (Get-AuthHeaders 'application/octet-stream') -OutFile $dl -UseBasicParsing
    } else {
        Invoke-WebRequest -Uri $asset.url -Headers (Get-AuthHeaders $null) -OutFile $dl -UseBasicParsing
    }
    $hash = (Get-FileHash -LiteralPath $dl -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($hash -ne $asset.sha256.ToLowerInvariant()) {
        Remove-Item -LiteralPath $dl -Force
        throw "SHA-256 mismatch (expected $($asset.sha256), got $hash). Update aborted."
    }
    Log "Downloaded and verified $($asset.file)"

    if ($Policy -eq 'silent' -and -not $mandatory) {
        @{ version = $latest; file = $dl; sha256 = $hash } | ConvertTo-Json | Set-Content (Join-Path $stageDir 'staged.json')
        Log "Staged $latest; will apply on next launch."
        exit 11
    }

    Install-Asset $dl
    Remove-Item -Recurse -Force $stageDir -ErrorAction SilentlyContinue
    Log "Updated to $latest. $Signature"
    Restart-App
    exit 10
}
catch {
    Log "ERROR: $_"
    exit 1
}
